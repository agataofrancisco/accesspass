"""Script de seed: cria planos de assinatura. Idempotente."""

from __future__ import annotations

from app.db.session import session_scope
from app.db.models import Plan


def run() -> None:
    planos = [
        ("Plano Mensal", "Acesso a todos os cursos por 1 mês", 29.90, "monthly"),
        ("Plano Anual", "Acesso a todos os cursos por 1 ano (2 meses grátis)", 299.00, "yearly"),
    ]
    with session_scope() as session:
        for name, desc, price, interval in planos:
            exists = session.query(Plan).filter(Plan.name == name).first()
            if not exists:
                session.add(Plan(name=name, description=desc, price=price, interval=interval))
    print("Seed concluído (idempotente).")


if __name__ == "__main__":
    run()
