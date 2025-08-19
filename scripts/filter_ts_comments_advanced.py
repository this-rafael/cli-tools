#!/usr/bin/env python3
"""
Script avançado para filtrar arquivos TypeScript que tiveram comentários adicionados no git diff.
Suporta diferentes tipos de diff e opções personalizadas.
"""

import subprocess
import re
import sys
import os
import argparse
from typing import List, Set


def check_git_ref_exists(ref: str) -> bool:
    """Verifica se uma referência git (branch, commit, tag) existe."""
    try:
        subprocess.run(['git', 'rev-parse', '--verify', ref], 
                      capture_output=True, check=True)
        return True
    except subprocess.CalledProcessError:
        return False


def fetch_remote_branch(branch: str) -> bool:
    """Tenta fazer fetch de uma branch remota se necessário."""
    if '/' in branch and branch.startswith(('origin/', 'upstream/')):
        remote, branch_name = branch.split('/', 1)
        try:
            print(f"🔄 Fazendo fetch do remote '{remote}'...")
            subprocess.run(['git', 'fetch', remote], 
                          capture_output=True, check=True)
            return True
        except subprocess.CalledProcessError as e:
            print(f"⚠️  Aviso: Não foi possível fazer fetch do remote '{remote}': {e}")
            return False
    return True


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
        if e.stderr:
            print(f"Saída de erro: {e.stderr}", file=sys.stderr)
        sys.exit(1)
    except FileNotFoundError:
        print("Git não encontrado. Certifique-se de que o git está instalado.", file=sys.stderr)
        sys.exit(1)


def is_typescript_file(filename: str) -> bool:
    """Verifica se o arquivo é TypeScript (.ts, .tsx, .js, .jsx)."""
    return filename.endswith(('.ts', '.tsx', '.js', '.jsx'))


def has_comment_addition(diff_content: str, comment_patterns: List[str]) -> bool:
    """
    Verifica se o diff contém adições de comentários.
    Procura por linhas que começam com '+' e contêm padrões de comentário.
    """
    lines = diff_content.split('\n')
    
    for pattern in comment_patterns:
        comment_regex = re.compile(pattern)
        for line in lines:
            if comment_regex.match(line):
                return True
    
    return False


def parse_git_diff(diff_output: str, comment_patterns: List[str]) -> Set[str]:
    """
    Analisa a saída do git diff e retorna arquivos com comentários adicionados.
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
                if has_comment_addition('\n'.join(current_diff), comment_patterns):
                    files_with_comments.add(current_file)
            
            # Extrai o nome do arquivo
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
        if has_comment_addition('\n'.join(current_diff), comment_patterns):
            files_with_comments.add(current_file)
    
    return files_with_comments


def get_detailed_comments(diff_output: str, file_path: str) -> List[str]:
    """Extrai as linhas de comentário específicas adicionadas em um arquivo."""
    comments = []
    in_file = False
    
    lines = diff_output.split('\n')
    comment_pattern = re.compile(r'^\+.*//\s*(.+)')
    
    for line in lines:
        if line.startswith(f'diff --git') and file_path in line:
            in_file = True
            continue
        elif line.startswith('diff --git') and in_file:
            break
        
        if in_file:
            match = comment_pattern.match(line)
            if match:
                comment_text = match.group(1).strip()
                if comment_text:  # Ignora comentários vazios
                    comments.append(comment_text)
    
    return comments


def main():
    """Função principal do script."""
    parser = argparse.ArgumentParser(
        description='Filtra arquivos TypeScript/JavaScript com comentários adicionados no git diff'
    )
    parser.add_argument(
        '--staged', 
        action='store_true', 
        help='Analisa arquivos staged (git diff --staged)'
    )
    parser.add_argument(
        '--commit', 
        type=str, 
        help='Compara com um commit específico (ex: HEAD~1)'
    )
    parser.add_argument(
        '--branch', 
        type=str, 
        help='Compara com uma branch específica (ex: origin/develop, main, feature/xyz)'
    )
    parser.add_argument(
        '--origin-develop', 
        action='store_true', 
        help='Shortcut para --branch origin/develop'
    )
    parser.add_argument(
        '--origin-main', 
        action='store_true', 
        help='Shortcut para --branch origin/main'
    )
    parser.add_argument(
        '--detailed', 
        action='store_true', 
        help='Mostra os comentários específicos adicionados'
    )
    parser.add_argument(
        '--include-js', 
        action='store_true', 
        help='Inclui arquivos .js e .jsx além de .ts e .tsx'
    )
    
    args = parser.parse_args()
    
    # Processa shortcuts de branch
    if args.origin_develop:
        args.branch = 'origin/develop'
    elif args.origin_main:
        args.branch = 'origin/main'
    
    # Verifica se múltiplas opções de diff foram especificadas
    diff_options = sum([bool(args.staged), bool(args.commit), bool(args.branch)])
    if diff_options > 1:
        print("❌ Erro: Especifique apenas uma opção de diff (--staged, --commit, --branch, etc.)", file=sys.stderr)
        sys.exit(1)
    
    print("🔍 Analisando git diff para arquivos com comentários adicionados...")
    
    # Verifica se estamos em um repositório git
    try:
        subprocess.run(['git', 'rev-parse', '--git-dir'], 
                      capture_output=True, check=True)
    except subprocess.CalledProcessError:
        print("❌ Erro: Não é um repositório git ou git não está disponível.", file=sys.stderr)
        sys.exit(1)
    
    # Monta o comando git diff
    git_command = ['git', 'diff']
    
    if args.staged:
        git_command.append('--staged')
        print("📊 Executando git diff --staged...")
    elif args.commit:
        git_command.append(args.commit)
        print(f"📊 Executando git diff {args.commit}...")
    elif args.branch:
        # Verifica se a branch existe
        if not check_git_ref_exists(args.branch):
            print(f"⚠️  Branch '{args.branch}' não encontrada localmente.")
            
            # Tenta fazer fetch se for uma branch remota
            if fetch_remote_branch(args.branch):
                if not check_git_ref_exists(args.branch):
                    print(f"❌ Erro: Branch '{args.branch}' não existe.", file=sys.stderr)
                    print(f"💡 Branches disponíveis:", file=sys.stderr)
                    try:
                        branches_output = run_git_command(['git', 'branch', '-a'])
                        for line in branches_output.split('\n')[:10]:  # Mostra apenas as primeiras 10
                            if line.strip():
                                print(f"   {line.strip()}", file=sys.stderr)
                    except:
                        pass
                    sys.exit(1)
            else:
                print(f"❌ Erro: Não foi possível verificar a branch '{args.branch}'.", file=sys.stderr)
                sys.exit(1)
        
        git_command.append(args.branch)
        print(f"📊 Executando git diff {args.branch}...")
    else:
        print("📊 Executando git diff...")
    
    # Executa git diff
    diff_output = run_git_command(git_command)
    
    if not diff_output.strip():
        if args.staged:
            print("ℹ️  Nenhuma alteração staged encontrada.")
        else:
            print("ℹ️  Nenhuma alteração encontrada no working directory.")
        print("💡 Dica: Execute 'git add' nos arquivos que deseja analisar.")
        return
    
    # Define padrões de comentário
    comment_patterns = [
        r'^\+.*//\s*.+',  # Comentários de linha TypeScript/JavaScript
    ]
    
    # Analisa o diff
    file_extensions = ".ts/.tsx"
    if args.include_js:
        file_extensions += "/.js/.jsx"
    
    print(f"🔎 Analisando arquivos {file_extensions}...")
    files_with_comments = parse_git_diff(diff_output, comment_patterns)
    
    # Exibe resultados
    if files_with_comments:
        print(f"\n✅ Encontrados {len(files_with_comments)} arquivo(s) com comentários adicionados:")
        print("=" * 60)
        
        for file_path in sorted(files_with_comments):
            print(f"📝 {file_path}")
            
            if args.detailed:
                comments = get_detailed_comments(diff_output, file_path)
                for comment in comments:
                    print(f"   💬 // {comment}")
                print()
        
        print("=" * 60)
    else:
        print(f"\n❌ Nenhum arquivo {file_extensions} com comentários adicionados encontrado.")
        print("💡 O script procura por linhas adicionadas que contenham '//' seguido de texto.")


if __name__ == "__main__":
    main()
