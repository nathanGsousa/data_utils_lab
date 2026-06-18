from __future__ import annotations

from pathlib import Path


class FileManager:
    """Operacoes simples de caminho usadas pelas ferramentas do sistema."""

    @staticmethod
    def resolve_path(path: str | Path) -> Path:
        return Path(path).expanduser().resolve()

    @staticmethod
    def ensure_output_folder(path: str | Path) -> Path:
        output_path = FileManager.resolve_path(path)
        output_path.mkdir(parents=True, exist_ok=True)
        return output_path

    @staticmethod
    def require_existing_file(path: str | Path, suffix: str | None = None) -> Path:
        file_path = FileManager.resolve_path(path)

        if not file_path.exists():
            raise FileNotFoundError(f"Arquivo nao encontrado: {file_path}")

        if not file_path.is_file():
            raise ValueError(f"O caminho informado nao e um arquivo: {file_path}")

        if suffix and file_path.suffix.lower() != suffix.lower():
            raise ValueError(f"O arquivo precisa estar no formato {suffix}: {file_path}")

        return file_path

    @staticmethod
    def require_existing_folder(path: str | Path) -> Path:
        folder_path = FileManager.resolve_path(path)

        if not folder_path.exists():
            raise FileNotFoundError(f"Pasta nao encontrada: {folder_path}")

        if not folder_path.is_dir():
            raise NotADirectoryError(f"O caminho informado nao e uma pasta: {folder_path}")

        return folder_path
