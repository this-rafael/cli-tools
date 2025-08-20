#!/usr/bin/env python3
"""
Script para gerar diff entre branches em formato YAML
Autor: Assistant
Data: 20 de agosto de 2025
"""

import argparse
import subprocess
import sys
import yaml
import re
from pathlib import Path
from typing import Dict, List, Any

def run_git_command(command: List[str], cwd: str = ".") -> str:
    """Executa um comando git e retorna a saída."""
    try:
        result = subprocess.run(
            command, 
            cwd=cwd, 
            capture_output=True, 
            text=True, 
            check=True
        )
        return result.stdout
    except subprocess.CalledProcessError as e:
        print(f"Erro ao executar comando git: {e}", file=sys.stderr)
        print(f"Comando: {' '.join(command)}", file=sys.stderr)
        print(f"Erro: {e.stderr}", file=sys.stderr)
        sys.exit(1)

def get_branch_list(cwd: str = ".") -> List[str]:
    """Obtém lista de branches disponíveis."""
    output = run_git_command(["git", "branch", "-a"], cwd)
    branches = []
    for line in output.split('\n'):
        line = line.strip()
        if line and not line.startswith('*'):
            # Remove prefixos como 'remotes/origin/'
            branch = line.replace('remotes/origin/', '').replace('remotes/', '')
            if branch not in branches and branch != 'HEAD':
                branches.append(branch)
    return sorted(branches)

def parse_diff_output(diff_output: str) -> Dict[str, Any]:
    """Parse da saída do git diff para extrair informações estruturadas."""
    alteracoes = {}
    
    # Split por arquivos (linhas que começam com 'diff --git')
    file_sections = re.split(r'^diff --git', diff_output, flags=re.MULTILINE)
    
    for section in file_sections:
        if not section.strip():
            continue
            
        lines = section.strip().split('\n')
        
        # Encontrar o nome do arquivo
        file_path = None
        for line in lines:
            if line.startswith(' a/') and ' b/' in line:
                # Formato: " a/path/to/file b/path/to/file"
                parts = line.split(' b/')
                if len(parts) == 2:
                    file_path = parts[0].replace(' a/', '')
                    break
            elif line.startswith('a/') and line.count(' ') >= 1:
                # Formato alternativo
                parts = line.split(' ')
                if len(parts) >= 2 and parts[1].startswith('b/'):
                    file_path = parts[0][2:]  # Remove 'a/'
                    break
        
        if not file_path:
            continue
            
        # Extrair estatísticas do arquivo
        additions = 0
        deletions = 0
        changes = []
        
        # Procurar por linhas de mudança
        in_diff_content = False
        current_hunk = None
        
        for line in lines:
            # Detectar início do conteúdo do diff
            if line.startswith('@@'):
                in_diff_content = True
                current_hunk = line
                continue
                
            if in_diff_content:
                if line.startswith('+') and not line.startswith('+++'):
                    additions += 1
                    changes.append({
                        'tipo': 'adicao',
                        'linha': line[1:],  # Remove o '+'
                        'contexto': current_hunk
                    })
                elif line.startswith('-') and not line.startswith('---'):
                    deletions += 1
                    changes.append({
                        'tipo': 'remocao',
                        'linha': line[1:],  # Remove o '-'
                        'contexto': current_hunk
                    })
        
        # Identificar tipo de mudança no arquivo
        file_status = "modificado"
        for line in lines:
            if "new file mode" in line:
                file_status = "novo_arquivo"
                break
            elif "deleted file mode" in line:
                file_status = "arquivo_deletado"
                break
        
        # Criar entrada para o arquivo
        arquivo_nome = Path(file_path).name
        alteracoes[arquivo_nome] = {
            'path': file_path,
            'status': file_status,
            'estatisticas': {
                'adicoes': additions,
                'remocoes': deletions,
                'total_mudancas': additions + deletions
            },
            'alteracoes': changes
        }
    
    return alteracoes

def format_changes_summary(alteracoes: Dict[str, Any]) -> str:
    """Cria um resumo das alterações em formato texto."""
    total_files = len(alteracoes)
    total_additions = sum(arquivo['estatisticas']['adicoes'] for arquivo in alteracoes.values())
    total_deletions = sum(arquivo['estatisticas']['remocoes'] for arquivo in alteracoes.values())
    
    summary = f"{total_files} arquivo(s) alterado(s), {total_additions} inserção(ões)(+), {total_deletions} deleção(ões)(-)"
    return summary

def main():
    parser = argparse.ArgumentParser(
        description='Gera diff entre branches em formato YAML',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemplos de uso:
  %(prog)s main feature/nova-funcionalidade
  %(prog)s --list-branches
  %(prog)s main develop --output diff.yaml
  %(prog)s main develop --summary-only
        """
    )
    
    parser.add_argument('branch1', nargs='?', help='Branch base (ex: main)')
    parser.add_argument('branch2', nargs='?', help='Branch para comparar (ex: feature/nova-funcionalidade)')
    parser.add_argument('--output', '-o', help='Arquivo de saída (default: stdout)')
    parser.add_argument('--list-branches', '-l', action='store_true', help='Lista branches disponíveis')
    parser.add_argument('--summary-only', '-s', action='store_true', help='Mostra apenas o resumo das alterações')
    parser.add_argument('--repo-path', '-r', default='.', help='Caminho para o repositório git (default: .)')
    
    args = parser.parse_args()
    
    # Verificar se estamos em um repositório git
    try:
        run_git_command(["git", "rev-parse", "--git-dir"], args.repo_path)
    except SystemExit:
        print("Erro: Não foi possível encontrar um repositório git no diretório especificado.", file=sys.stderr)
        sys.exit(1)
    
    # Listar branches se solicitado
    if args.list_branches:
        print("Branches disponíveis:")
        branches = get_branch_list(args.repo_path)
        for branch in branches:
            print(f"  - {branch}")
        return
    
    # Validar argumentos
    if not args.branch1 or not args.branch2:
        print("Erro: É necessário especificar duas branches para comparação.", file=sys.stderr)
        print("Use --list-branches para ver as branches disponíveis.", file=sys.stderr)
        sys.exit(1)
    
    # Obter diff entre as branches
    print(f"Comparando {args.branch1}...{args.branch2}", file=sys.stderr)
    
    diff_output = run_git_command([
        "git", "diff", 
        f"{args.branch1}...{args.branch2}"
    ], args.repo_path)
    
    if not diff_output.strip():
        print(f"Nenhuma diferença encontrada entre {args.branch1} e {args.branch2}")
        return
    
    # Processar diff
    alteracoes = parse_diff_output(diff_output)
    
    # Preparar estrutura final
    resultado = {
        'comparacao': {
            'branch_base': args.branch1,
            'branch_comparacao': args.branch2,
            'resumo': format_changes_summary(alteracoes)
        },
        'alteracoes': alteracoes
    }
    
    # Gerar saída
    if args.summary_only:
        print(f"Resumo: {resultado['comparacao']['resumo']}")
        print(f"Arquivos alterados:")
        for nome_arquivo, info in alteracoes.items():
            status_icon = "📝" if info['status'] == "modificado" else "➕" if info['status'] == "novo_arquivo" else "🗑️"
            print(f"  {status_icon} {info['path']} (+{info['estatisticas']['adicoes']}, -{info['estatisticas']['remocoes']})")
    else:
        yaml_output = yaml.dump(resultado, default_flow_style=False, allow_unicode=True, indent=2)
        
        if args.output:
            with open(args.output, 'w', encoding='utf-8') as f:
                f.write(yaml_output)
            print(f"Diff salvo em: {args.output}", file=sys.stderr)
        else:
            print(yaml_output)

if __name__ == "__main__":
    main()
