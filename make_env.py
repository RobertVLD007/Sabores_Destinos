#!/usr/bin/env python3
"""
make_env.py — Bootstrap automatizado do projeto Sabores & Destinos.

Uso:
    python make_env.py

Funcionalidades:
    1. Detecta SO (Windows/Linux/Mac)
    2. Cria virtualenv (venv/) se não existir
    3. Instala dependências via pip install -e ".[dev,test]"
    4. Gera .env.dev, .env.prod, .env.test a partir do .env existente (ou interativo)
    5. Exibe instruções de ativação
"""

import os
import sys
import secrets
import subprocess
import shutil
from pathlib import Path


# ==================== DETECÇÃO DE PLATAFORMA ====================

def detect_platform() -> str:
    """Retorna 'windows', 'linux' ou 'darwin'."""
    if sys.platform.startswith('win'):
        return 'windows'
    elif sys.platform.startswith('darwin'):
        return 'darwin'
    return 'linux'


def find_python() -> Path:
    """Localiza o executável Python >= 3.10 no PATH."""
    # Tenta python (Windows) ou python3 (Unix)
    candidates = ['python', 'python3'] if detect_platform() == 'windows' else ['python3', 'python']
    
    for name in candidates:
        path = shutil.which(name)
        if path:
            try:
                result = subprocess.run(
                    [path, '--version'],
                    capture_output=True, text=True, timeout=10
                )
                version_str = result.stdout.strip().replace('Python ', '')
                major, minor = int(version_str.split('.')[0]), int(version_str.split('.')[1])
                if major >= 3 and minor >= 10:
                    return Path(path)
            except (subprocess.SubprocessError, ValueError, IndexError):
                continue
    
    print("❌ Erro: Python 3.10+ é necessário mas não foi encontrado no PATH.")
    print("   Baixe em: https://www.python.org/downloads/")
    sys.exit(1)


# ==================== VIRTUALENV ====================

def create_venv(project_dir: Path) -> Path:
    """Cria venv/ se não existir. Retorna o caminho do venv."""
    venv_path = project_dir / 'venv'
    
    if venv_path.exists():
        print(f"✅ venv/ já existe em: {venv_path}")
        return venv_path
    
    python = find_python()
    print(f"📦 Criando virtualenv com {python}...")
    
    result = subprocess.run(
        [str(python), '-m', 'venv', str(venv_path)],
        capture_output=True, text=True
    )
    
    if result.returncode != 0:
        print(f"❌ Erro ao criar venv: {result.stderr}")
        sys.exit(1)
    
    print(f"✅ venv/ criado em: {venv_path}")
    return venv_path


def _get_pip(venv_path: Path) -> Path:
    """Retorna o caminho do pip dentro do venv."""
    platform = detect_platform()
    if platform == 'windows':
        return venv_path / 'Scripts' / 'pip.exe'
    return venv_path / 'bin' / 'pip'


def install_deps(venv_path: Path, project_dir: Path):
    """Instala dependências do projeto via pip."""
    pip_exe = _get_pip(venv_path)
    
    if not pip_exe.exists():
        print(f"❌ pip não encontrado em: {pip_exe}")
        sys.exit(1)
    
    # Atualizar pip
    print("📦 Atualizando pip...")
    subprocess.run(
        [str(pip_exe), 'install', '--upgrade', 'pip'],
        capture_output=True, text=True
    )
    
    # Instalar projeto com extras dev e test
    print("📦 Instalando dependências (pode demorar alguns minutos)...")
    result = subprocess.run(
        [str(pip_exe), 'install', '-e', '.[dev,test]'],
        cwd=str(project_dir),
        text=True
    )
    
    if result.returncode != 0:
        print("❌ Erro ao instalar dependências.")
        sys.exit(1)
    
    print("✅ Todas as dependências instaladas com sucesso!")


# ==================== GERAÇÃO DE ARQUIVOS .ENV ====================

def _read_existing_env(project_dir: Path) -> dict:
    """Lê o .env existente e retorna como dicionário."""
    env_file = project_dir / '.env'
    env_vars = {}
    
    if not env_file.exists():
        return env_vars
    
    with open(env_file, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            if '=' in line:
                key, _, value = line.partition('=')
                env_vars[key.strip()] = value.strip()
    
    return env_vars


def prompt_secret(name: str, default: str = '') -> str:
    """Input interativo para chaves sensíveis."""
    display = f"{default[:12]}..." if len(default) > 12 else default
    value = input(f"  {name} [{display}]: ").strip()
    return value if value else default


def generate_env_files(project_dir: Path):
    """Gera .env.dev, .env.prod e .env.test."""
    existing = _read_existing_env(project_dir)
    
    # Valores padrão
    mongo_uri = existing.get('MONGO_URI', 'mongodb://localhost:27017/sabores_destinos')
    jwt_key = existing.get('JWT_SECRET_KEY', 'dev-jwt-key')
    mapbox = existing.get('MAPBOX_ACCESS_TOKEN', '')
    gemini = existing.get('GEMINI_API_KEY', '')
    secret = existing.get('SECRET_KEY', 'dev-secret-key')
    
    if not existing:
        print("\n🔑 Nenhum .env encontrado. Vamos configurar as chaves:")
        mongo_uri = prompt_secret('MONGO_URI', mongo_uri)
        jwt_key = prompt_secret('JWT_SECRET_KEY', jwt_key)
        mapbox = prompt_secret('MAPBOX_ACCESS_TOKEN', mapbox)
        gemini = prompt_secret('GEMINI_API_KEY', gemini)
        secret = prompt_secret('SECRET_KEY', secret)
    
    files = {
        '.env.dev': (
            "# Sabores & Destinos - Ambiente de DESENVOLVIMENTO\n"
            "FLASK_ENV=development\n"
            "FLASK_DEBUG=1\n"
            "\n"
            "# MongoDB\n"
            f"MONGO_URI={mongo_uri}\n"
            "\n"
            "# JWT\n"
            f"JWT_SECRET_KEY={jwt_key}\n"
            "\n"
            "# Mapbox (para busca de POIs)\n"
            f"MAPBOX_ACCESS_TOKEN={mapbox}\n"
            "\n"
            "# Google Gemini (para o chatbot IA)\n"
            f"GEMINI_API_KEY={gemini}\n"
            "\n"
            "# Flask\n"
            f"SECRET_KEY={secret}\n"
        ),
        '.env.prod': (
            "# Sabores & Destinos - Ambiente de PRODUÇÃO\n"
            "# ⚠️  TODAS as chaves abaixo DEVEM ser definidas antes do deploy.\n"
            "FLASK_ENV=production\n"
            "FLASK_DEBUG=0\n"
            "\n"
            "# MongoDB\n"
            f"MONGO_URI={mongo_uri}\n"
            "\n"
            "# JWT\n"
            f"JWT_SECRET_KEY={secrets.token_hex(32)}\n"
            "\n"
            "# Mapbox\n"
            f"MAPBOX_ACCESS_TOKEN={mapbox}\n"
            "\n"
            "# Google Gemini\n"
            f"GEMINI_API_KEY={gemini}\n"
            "\n"
            "# Flask\n"
            f"SECRET_KEY={secrets.token_hex(32)}\n"
        ),
        '.env.test': (
            "# Sabores & Destinos - Ambiente de TESTES\n"
            "FLASK_ENV=testing\n"
            "TESTING=1\n"
            "WTF_CSRF_ENABLED=0\n"
            "\n"
            "# MongoDB (banco separado para testes)\n"
            "MONGO_URI=mongodb://localhost:27017/sabores_destinos_test\n"
            "\n"
            "# JWT\n"
            "JWT_SECRET_KEY=test-jwt-secret-key\n"
            "\n"
            "# Mapbox\n"
            f"MAPBOX_ACCESS_TOKEN={mapbox}\n"
            "\n"
            "# Google Gemini\n"
            f"GEMINI_API_KEY={gemini}\n"
            "\n"
            "# Flask\n"
            "SECRET_KEY=test-secret-key-not-for-production\n"
        ),
    }
    
    for filename, content in files.items():
        filepath = project_dir / filename
        if filepath.exists():
            overwrite = input(f"\n⚠️  {filename} já existe. Sobrescrever? [s/N]: ").strip().lower()
            if overwrite != 's':
                print(f"   ⏭️  Mantendo {filename} existente.")
                continue
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"✅ {filename} criado com sucesso!")


# ==================== RESUMO FINAL ====================

def print_summary():
    """Exibe instruções finais."""
    platform = detect_platform()
    activate = r'venv\Scripts\activate' if platform == 'windows' else 'source venv/bin/activate'
    env_cmd = 'set' if platform == 'windows' else 'export'
    
    print(f"""
╔═══════════════════════════════════════════════════════╗
║  ✅ Setup completo!                                   ║
╠═══════════════════════════════════════════════════════╣
║                                                       ║
║  Para ativar o ambiente:                              ║
║    {activate:<51}║
║                                                       ║
║  Para rodar o projeto:                                ║
║    python run.py                                      ║
║                                                       ║
║  Para rodar testes:                                   ║
║    {env_cmd} FLASK_ENV=testing                           ║
║    pytest -v                                          ║
║                                                       ║
║  Ambientes disponíveis:                               ║
║    .env.dev  — Desenvolvimento (padrão)               ║
║    .env.prod — Produção (chaves seguras geradas)      ║
║    .env.test — Testes (CSRF desabilitado)             ║
║                                                       ║
╚═══════════════════════════════════════════════════════╝
""")


# ==================== MAIN ====================

def main():
    """Função principal — orquestra o bootstrap."""
    print("🚀 Sabores & Destinos — Bootstrap do Projeto")
    print("=" * 50)
    
    project_dir = Path(__file__).parent.resolve()
    
    # 1. Criar venv
    print("\n📁 PASSO 1/4: Virtualenv")
    venv_path = create_venv(project_dir)
    
    # 2. Instalar dependências
    print("\n📁 PASSO 2/4: Dependências")
    install_deps(venv_path, project_dir)
    
    # 3. Gerar arquivos de ambiente
    print("\n📁 PASSO 3/4: Arquivos de Ambiente")
    generate_env_files(project_dir)
    
    # 4. Resumo
    print("\n📁 PASSO 4/4: Finalização")
    print_summary()


if __name__ == '__main__':
    main()
