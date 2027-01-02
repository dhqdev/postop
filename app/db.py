"""Banco de dados (Postgres em produção, SQLite nos testes/dev)."""

from __future__ import annotations

import time
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import datetime, timezone

from sqlalchemy import (
    JSON,
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    create_engine,
    inspect,
    text,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, sessionmaker

from .config import config


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Base(DeclarativeBase):
    pass


class Setting(Base):
    __tablename__ = "settings"
    key: Mapped[str] = mapped_column(String(100), primary_key=True)
    value: Mapped[str] = mapped_column(Text, default="")
    encrypted: Mapped[bool] = mapped_column(default=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)


class Job(Base):
    __tablename__ = "jobs"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    kind: Mapped[str] = mapped_column(String(30), index=True)  # canal | tiktok_post
    status: Mapped[str] = mapped_column(
        String(20), default="queued", index=True
    )  # queued|running|done|error|canceled
    title: Mapped[str] = mapped_column(String(300), default="")
    stage: Mapped[str] = mapped_column(String(300), default="Na fila")
    progress: Mapped[int] = mapped_column(Integer, default=0)
    params: Mapped[dict] = mapped_column(JSON, default=dict)
    result: Mapped[dict] = mapped_column(JSON, default=dict)
    error: Mapped[str] = mapped_column(Text, default="")
    cost_usd: Mapped[float] = mapped_column(Float, default=0.0)
    log: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class Video(Base):
    __tablename__ = "videos"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    job_id: Mapped[int | None] = mapped_column(
        ForeignKey("jobs.id", ondelete="SET NULL"), nullable=True, index=True
    )
    kind: Mapped[str] = mapped_column(String(30), default="youtube")
    title: Mapped[str] = mapped_column(String(300), default="")
    caption: Mapped[str] = mapped_column(Text, default="")  # legenda/descrição do post
    hashtags: Mapped[str] = mapped_column(Text, default="")
    file_path: Mapped[str] = mapped_column(String(500))  # relativo a media_dir
    thumb_path: Mapped[str] = mapped_column(String(500), default="")
    duration: Mapped[float] = mapped_column(Float, default=0.0)
    score: Mapped[float] = mapped_column(Float, default=0.0)
    meta: Mapped[dict] = mapped_column(JSON, default=dict)
    tiktok_status: Mapped[str] = mapped_column(
        String(40), default=""
    )  # ""|queued|uploading|processing|published|inbox|error
    tiktok_publish_id: Mapped[str] = mapped_column(String(200), default="")
    tiktok_error: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class Product(Base):
    """Produto seu, divulgado dentro dos vídeos e na página de links."""

    __tablename__ = "products"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(200))
    description: Mapped[str] = mapped_column(Text, default="")
    price: Mapped[str] = mapped_column(String(60), default="")  # texto livre: "R$ 47", "grátis"
    url: Mapped[str] = mapped_column(String(500), default="")
    cta: Mapped[str] = mapped_column(String(40), default="LINK NA BIO")  # botão que aparece no vídeo
    pitch: Mapped[str] = mapped_column(Text, default="")  # o que o apresentador fala
    image_path: Mapped[str] = mapped_column(String(500), default="")  # relativo a media_dir
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    clicks: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class Idea(Base):
    """Banco de ideias: cada uma vira um roteiro."""

    __tablename__ = "ideas"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    theme: Mapped[str] = mapped_column(String(40), index=True)
    title: Mapped[str] = mapped_column(String(300))
    angle: Mapped[str] = mapped_column(Text, default="")
    reference: Mapped[str] = mapped_column(String(80), default="")
    status: Mapped[str] = mapped_column(String(20), default="nova", index=True)  # nova|usada
    source: Mapped[str] = mapped_column(String(20), default="manual")  # manual|ia|radar
    # radar: {fato, gancho, url, fonte, data, calor}
    extra: Mapped[dict | None] = mapped_column(JSON, default=dict, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class Episode(Base):
    """Um vídeo do canal, do roteiro até o post."""

    __tablename__ = "episodes"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(300), default="")
    theme: Mapped[str] = mapped_column(String(40), default="", index=True)
    look: Mapped[str] = mapped_column(String(20), default="papel")
    # roteiro | aprovar_roteiro | fila | gravando | aprovar_video | pronto | postado | erro
    status: Mapped[str] = mapped_column(String(20), default="roteiro", index=True)
    script: Mapped[dict] = mapped_column(JSON, default=dict)  # {titulo, legenda, hashtags, cenas, ...}
    options: Mapped[dict] = mapped_column(JSON, default=dict)  # voz, música, tamanho, IA, produto...
    slug: Mapped[str] = mapped_column(String(80), default="", index=True)  # roteiro pronto usado
    origin: Mapped[str] = mapped_column(String(20), default="manual")  # manual | piloto
    product_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    idea_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    job_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    video_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    error: Mapped[str] = mapped_column(Text, default="")
    scheduled_for: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)


class Expense(Base):
    """Cada centavo gasto com IA, do jeito que o OpenRouter cobrou."""

    __tablename__ = "expenses"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    kind: Mapped[str] = mapped_column(String(20), index=True)  # roteiro | imagem | video
    model: Mapped[str] = mapped_column(String(120), default="")
    usd: Mapped[float] = mapped_column(Float, default=0.0)
    units: Mapped[float] = mapped_column(Float, default=1.0)  # imagens ou segundos de vídeo
    look: Mapped[str] = mapped_column(String(20), default="")
    job_id: Mapped[int | None] = mapped_column(Integer, nullable=True, index=True)
    episode_id: Mapped[int | None] = mapped_column(Integer, nullable=True, index=True)
    note: Mapped[str] = mapped_column(String(300), default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)


def iso(d: datetime | None) -> str | None:
    """Data com fuso, para o navegador não adivinhar (o SQLite devolve sem)."""
    return (d if d.tzinfo else d.replace(tzinfo=timezone.utc)).isoformat() if d else None


def _make_engine(url: str):
    if url.startswith("postgres://"):
        url = "postgresql://" + url[len("postgres://") :]
    if url.startswith("postgresql://"):
        url = "postgresql+psycopg://" + url[len("postgresql://") :]
    kwargs: dict = {"pool_pre_ping": True}
    if url.startswith("sqlite"):
        kwargs["connect_args"] = {"check_same_thread": False}
    return create_engine(url, **kwargs)


engine = _make_engine(config.database_url)
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)


def init_db(retries: int = 60) -> None:
    """Cria as tabelas. Espera o Postgres subir (útil no Swarm)."""
    if config.database_url.startswith("sqlite"):
        config.data_dir.mkdir(parents=True, exist_ok=True)
    last: Exception | None = None
    for _ in range(retries):
        try:
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            Base.metadata.create_all(engine)
            _completa_colunas()
            return
        except Exception as exc:  # pragma: no cover - depende do ambiente
            last = exc
            time.sleep(2)
    raise RuntimeError(f"Banco de dados indisponível: {last}")


def _completa_colunas() -> None:
    """Coluna nova em tabela que já existe: o create_all não cria, então entra aqui (sempre opcional, sem mexer no resto)."""
    for tabela in Base.metadata.sorted_tables:
        tem = {c["name"] for c in inspect(engine).get_columns(tabela.name)}
        for c in tabela.columns:
            if c.name in tem:
                continue
            tipo = c.type.compile(dialect=engine.dialect)
            try:
                with engine.begin() as conn:
                    conn.execute(text(f'ALTER TABLE {tabela.name} ADD COLUMN "{c.name}" {tipo}'))
            except Exception:  # o painel e o worker sobem juntos: o outro pode ter criado primeiro
                if c.name not in {x["name"] for x in inspect(engine).get_columns(tabela.name)}:
                    raise


@contextmanager
def session_scope() -> Iterator[Session]:
    s = SessionLocal()
    try:
        yield s
        s.commit()
    except Exception:
        s.rollback()
        raise
    finally:
        s.close()


def get_db() -> Iterator[Session]:
    s = SessionLocal()
    try:
        yield s
    finally:
        s.close()
