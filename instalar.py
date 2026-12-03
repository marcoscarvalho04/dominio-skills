"""Copia skills/* deste repo para ~/.claude/skills/.

    python instalar.py [--destino <pasta de skills>]

Copia (não symlink) para que a skill instalada funcione mesmo sem o repo
montado. Uma skill de mesmo nome que não veio daqui nunca é sobrescrita: o
instalador para e diz qual é.
"""

import argparse
import shutil
import sys
from pathlib import Path

MARCA = ".instalado-por-dominios"
ORIGEM = Path(__file__).resolve().parent / "skills"


class SkillAlheia(Exception):
    pass


def skills_do_repo(origem: Path) -> list[Path]:
    return sorted(p for p in origem.iterdir() if (p / "SKILL.md").is_file())


def instalar(origem: Path, destino: Path) -> list[str]:
    skills = skills_do_repo(origem)
    # Confere todas antes de copiar qualquer uma: não deixa instalação pela metade.
    alheias = [s.name for s in skills if (destino / s.name).exists() and not (destino / s.name / MARCA).is_file()]
    if alheias:
        raise SkillAlheia(", ".join(str(destino / nome) for nome in alheias))
    for skill in skills:
        alvo = destino / skill.name
        if alvo.exists():
            shutil.rmtree(alvo)
        shutil.copytree(skill, alvo)
        (alvo / MARCA).write_text(f"instalado de {skill}\n", encoding="utf-8")
    return [s.name for s in skills]


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--destino", type=Path, default=Path.home() / ".claude" / "skills")
    args = parser.parse_args(argv)
    args.destino.mkdir(parents=True, exist_ok=True)
    try:
        instaladas = instalar(ORIGEM, args.destino)
    except SkillAlheia as erro:
        print(f"parado: já existe skill de mesmo nome não instalada por este repo: {erro}", file=sys.stderr)
        return 1
    for nome in instaladas:
        print(f"instalada: {args.destino / nome}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
