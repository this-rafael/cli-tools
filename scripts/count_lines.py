#!/usr/bin/env python3
"""
Exemplo de script adicional para demonstrar a extensibilidade do CliTools.
Este script conta linhas de código em arquivos Python.
"""

import os
import sys
import argparse
from typing import List, Dict


def count_lines_in_file(file_path: str) -> Dict[str, int]:
    """Conta diferentes tipos de linhas em um arquivo Python."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        total = len(lines)
        empty = sum(1 for line in lines if not line.strip())
        comments = sum(1 for line in lines if line.strip().startswith('#'))
        code = total - empty - comments
        
        return {
            'total': total,
            'code': code,
            'comments': comments,
            'empty': empty
        }
    except Exception as e:
        print(f"Erro ao ler arquivo {file_path}: {e}", file=sys.stderr)
        return {'total': 0, 'code': 0, 'comments': 0, 'empty': 0}


def find_python_files(directory: str) -> List[str]:
    """Encontra todos os arquivos Python em um diretório."""
    python_files = []
    for root, dirs, files in os.walk(directory):
        for file in files:
            if file.endswith('.py'):
                python_files.append(os.path.join(root, file))
    return python_files


def main():
    parser = argparse.ArgumentParser(
        description='Conta linhas de código em arquivos Python'
    )
    parser.add_argument(
        'path',
        nargs='?',
        default='.',
        help='Caminho do arquivo ou diretório (padrão: diretório atual)'
    )
    parser.add_argument(
        '--recursive',
        action='store_true',
        help='Busca recursivamente em subdiretórios'
    )
    
    args = parser.parse_args()
    
    if os.path.isfile(args.path) and args.path.endswith('.py'):
        # Analisar um único arquivo
        result = count_lines_in_file(args.path)
        print(f"📊 Análise do arquivo: {args.path}")
        print(f"   Total: {result['total']} linhas")
        print(f"   Código: {result['code']} linhas")
        print(f"   Comentários: {result['comments']} linhas")
        print(f"   Vazias: {result['empty']} linhas")
        
    elif os.path.isdir(args.path):
        # Analisar diretório
        if args.recursive:
            python_files = find_python_files(args.path)
        else:
            python_files = [
                os.path.join(args.path, f) 
                for f in os.listdir(args.path) 
                if f.endswith('.py') and os.path.isfile(os.path.join(args.path, f))
            ]
        
        if not python_files:
            print("❌ Nenhum arquivo Python encontrado.")
            return
        
        total_stats = {'total': 0, 'code': 0, 'comments': 0, 'empty': 0}
        
        print(f"📊 Análise de {len(python_files)} arquivo(s) Python:")
        print("=" * 60)
        
        for file_path in sorted(python_files):
            result = count_lines_in_file(file_path)
            rel_path = os.path.relpath(file_path, args.path)
            print(f"📄 {rel_path}")
            print(f"   Total: {result['total']} | Código: {result['code']} | Comentários: {result['comments']} | Vazias: {result['empty']}")
            
            for key in total_stats:
                total_stats[key] += result[key]
        
        print("=" * 60)
        print("📈 RESUMO TOTAL:")
        print(f"   Total: {total_stats['total']} linhas")
        print(f"   Código: {total_stats['code']} linhas ({total_stats['code']/total_stats['total']*100:.1f}%)")
        print(f"   Comentários: {total_stats['comments']} linhas ({total_stats['comments']/total_stats['total']*100:.1f}%)")
        print(f"   Vazias: {total_stats['empty']} linhas ({total_stats['empty']/total_stats['total']*100:.1f}%)")
        
    else:
        print(f"❌ Caminho não encontrado ou não é um arquivo Python: {args.path}")
        sys.exit(1)


if __name__ == "__main__":
    main()
