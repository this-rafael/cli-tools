#!/usr/bin/env python3
"""
Script para filtrar arquivos TypeScript que tiveram comentários adicionados no git diff.
Executa git diff e identifica arquivos .ts/.tsx que tiveram linhas de comentário (//) adicionadas.
"""

import subprocess
import re
import sys
import os
from typing import List, Set


def run_git_command(command: List[str]) -> str:
    """Executa um comando git e retorna a saída."""
    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            check=True,
            cwd=os.getcwd()
        )
        return result.stdout
    except subprocess.CalledProcessError as e:
        print(f"Erro ao executar comando git: {e}", file=sys.stderr)
        print(f"Saída de erro: {e.stderr}", file=sys.stderr)
        sys.exit(1)
    except FileNotFoundError:
        print("Git não encontrado. Certifique-se de que o git está instalado.", file=sys.stderr)
        sys.exit(1)


def is_typescript_file(filename: str) -> bool:
    """Verifica se o arquivo é TypeScript (.ts ou .tsx)."""
    return filename.endswith(('.ts', '.tsx'))


def has_comment_addition(diff_content: str) -> bool:
    """
    Verifica se o diff contém adições de comentários TypeScript.
    Procura por linhas que começam com '+' e contêm '//' seguido de algum texto.
    """
    lines = diff_content.split('\n')
    comment_pattern = re.compile(r'^\+.*//\s*.+')
    
    for line in lines:
        if comment_pattern.match(line):
            return True
    
    return False


def parse_git_diff(diff_output: str) -> Set[str]:
    """
    Analisa a saída do git diff e retorna arquivos TypeScript com comentários adicionados.
    """
    files_with_comments = set()
    current_file = None
    current_diff = []
    
    lines = diff_output.split('\n')
    
    for line in lines:
        # Identifica o início de um novo arquivo
        if line.startswith('diff --git'):
            # Processa o arquivo anterior se existir
            if current_file and is_typescript_file(current_file):
                if has_comment_addition('\n'.join(current_diff)):
                    files_with_comments.add(current_file)
            
            # Extrai o nome do arquivo
            # Formato: diff --git a/path/file.ts b/path/file.ts
            parts = line.split()
            if len(parts) >= 4:
                file_path = parts[3][2:]  # Remove 'b/' do início
                current_file = file_path
                current_diff = []
        
        # Adiciona linha ao diff atual
        if current_file:
            current_diff.append(line)
    
    # Processa o último arquivo
    if current_file and is_typescript_file(current_file):
        if has_comment_addition('\n'.join(current_diff)):
            files_with_comments.add(current_file)
    
    return files_with_comments


def main():
    """Função principal do script."""
    print("🔍 Analisando git diff para arquivos TypeScript com comentários adicionados...")
    
    # Verifica se estamos em um repositório git
    try:
        subprocess.run(['git', 'rev-parse', '--git-dir'], 
                      capture_output=True, check=True)
    except subprocess.CalledProcessError:
        print("❌ Erro: Não é um repositório git ou git não está disponível.", file=sys.stderr)
        sys.exit(1)
    
    # Executa git diff
    print("📊 Executando git diff...")
    diff_output = run_git_command(['git', 'diff'])
    
    if not diff_output.strip():
        print("ℹ️  Nenhuma alteração encontrada no working directory.")
        print("💡 Dica: Execute 'git add' nos arquivos que deseja analisar ou use 'git diff --staged' para arquivos staged.")
        return
    
    # Analisa o diff
    print("🔎 Analisando arquivos TypeScript...")
    files_with_comments = parse_git_diff(diff_output)
    
    # Exibe resultados
    if files_with_comments:
        print(f"\n✅ Encontrados {len(files_with_comments)} arquivo(s) TypeScript com comentários adicionados:")
        print("=" * 60)
        for file_path in sorted(files_with_comments):
            print(f"📝 {file_path}")
        print("=" * 60)
    else:
        print("\n❌ Nenhum arquivo TypeScript com comentários adicionados encontrado.")
        print("💡 O script procura por linhas adicionadas que contenham '//' seguido de texto.")


if __name__ == "__main__":
    main()
