#!/bin/bash

# CliTools - Porta de entrada para ferramentas CLI personalizadas
# Autor: Assistant
# Data: 19 de agosto de 2025

# Diretório base dos scripts
# Se for um symlink, resolve para o diretório real
SCRIPT_PATH="${BASH_SOURCE[0]}"
if [ -L "$SCRIPT_PATH" ]; then
    SCRIPT_PATH="$(readlink -f "$SCRIPT_PATH")"
fi
SCRIPT_DIR="$(cd "$(dirname "$SCRIPT_PATH")" && pwd)/scripts"
TOOL_NAME="clitools"

# Cores para output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
PURPLE='\033[0;35m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# Função para mostrar o header
show_header() {
    echo -e "${CYAN}╔══════════════════════════════════════════════════════════════╗${NC}"
    echo -e "${CYAN}║${NC}                        ${PURPLE}🛠️  CliTools${NC}                           ${CYAN}║${NC}"
    echo -e "${CYAN}║${NC}              Ferramentas CLI personalizadas                 ${CYAN}║${NC}"
    echo -e "${CYAN}╚══════════════════════════════════════════════════════════════╝${NC}"
    echo ""
}

# Função para mostrar ajuda
show_help() {
    show_header
    echo -e "${YELLOW}Uso:${NC} $TOOL_NAME [comando] [opções]"
    echo ""
    echo -e "${YELLOW}Comandos disponíveis:${NC}"
    echo ""
    
    # Lista scripts disponíveis automaticamente
    if [ -d "$SCRIPT_DIR" ]; then
        for script in "$SCRIPT_DIR"/*.py; do
            if [ -f "$script" ]; then
                script_name=$(basename "$script" .py)
                case "$script_name" in
                    "filter_ts_comments")
                        echo -e "  ${GREEN}ts-comments${NC}         Filtra arquivos TS/JS com comentários adicionados (versão simples)"
                        ;;
                    "filter_ts_comments_advanced")
                        echo -e "  ${GREEN}ts-comments-adv${NC}     Filtra arquivos TS/JS com comentários adicionados (versão avançada)"
                        ;;
                    "count_lines")
                        echo -e "  ${GREEN}count-lines${NC}         Conta linhas de código em arquivos Python"
                        ;;
                    "git_diff_yaml")
                        echo -e "  ${GREEN}diff-yaml${NC}           Gera diff entre branches em formato YAML"
                        ;;
                    *)
                        # Para scripts futuros, mostra o nome genérico
                        echo -e "  ${GREEN}${script_name}${NC}         Script: $(basename "$script")"
                        ;;
                esac
            fi
        done
    fi
    
    echo ""
    echo -e "${YELLOW}Comandos especiais:${NC}"
    echo -e "  ${GREEN}list${NC}                Lista todos os scripts disponíveis"
    echo -e "  ${GREEN}help${NC}                Mostra esta ajuda"
    echo -e "  ${GREEN}version${NC}             Mostra informações sobre a versão"
    echo -e "  ${GREEN}install${NC}             Instala o clitools no PATH do usuário"
    echo -e "  ${GREEN}uninstall${NC}           Remove o clitools do PATH do usuário"
    echo ""
    echo -e "${YELLOW}Exemplos:${NC}"
    echo -e "  ${CYAN}$TOOL_NAME ts-comments${NC}                    # Executa filtro básico"
    echo -e "  ${CYAN}$TOOL_NAME ts-comments-adv --staged${NC}       # Executa filtro avançado"
    echo -e "  ${CYAN}$TOOL_NAME ts-comments-adv --origin-develop${NC} # Compara com origin/develop"
    echo -e "  ${CYAN}$TOOL_NAME count-lines --recursive${NC}        # Conta linhas de código Python"
    echo -e "  ${CYAN}$TOOL_NAME diff-yaml main develop${NC}         # Gera diff YAML entre branches"
    echo -e "  ${CYAN}$TOOL_NAME diff-yaml --list-branches${NC}      # Lista branches disponíveis"
    echo -e "  ${CYAN}$TOOL_NAME ts-comments-adv --help${NC}         # Mostra ajuda do script específico"
    echo ""
}

# Função para listar scripts
list_scripts() {
    show_header
    echo -e "${YELLOW}Scripts disponíveis em:${NC} $SCRIPT_DIR"
    echo ""
    
    if [ -d "$SCRIPT_DIR" ]; then
        local count=0
        for script in "$SCRIPT_DIR"/*.py; do
            if [ -f "$script" ]; then
                count=$((count + 1))
                local script_name=$(basename "$script")
                local script_size=$(stat -c%s "$script" 2>/dev/null || echo "N/A")
                local script_date=$(stat -c%y "$script" 2>/dev/null | cut -d' ' -f1 || echo "N/A")
                
                echo -e "${GREEN}[$count]${NC} ${BLUE}$script_name${NC}"
                echo -e "     📁 Caminho: $script"
                echo -e "     📊 Tamanho: $script_size bytes"
                echo -e "     📅 Modificado: $script_date"
                echo ""
            fi
        done
        
        if [ $count -eq 0 ]; then
            echo -e "${RED}❌ Nenhum script Python encontrado no diretório.${NC}"
        else
            echo -e "${GREEN}✅ Total: $count script(s) encontrado(s).${NC}"
        fi
    else
        echo -e "${RED}❌ Diretório de scripts não encontrado: $SCRIPT_DIR${NC}"
    fi
}

# Função para mostrar versão
show_version() {
    show_header
    echo -e "${YELLOW}Versão:${NC} 1.0.0"
    echo -e "${YELLOW}Diretório base:${NC} $(dirname "$SCRIPT_PATH")"
    echo -e "${YELLOW}Diretório de scripts:${NC} $SCRIPT_DIR"
    echo -e "${YELLOW}Python:${NC} $(python3 --version 2>/dev/null || echo 'Não encontrado')"
    echo -e "${YELLOW}Git:${NC} $(git --version 2>/dev/null || echo 'Não encontrado')"
    echo ""
}

# Função para instalar no PATH
install_to_path() {
    local script_path="$SCRIPT_PATH"
    local bin_dir="$HOME/.local/bin"
    local symlink_path="$bin_dir/clitools"
    
    show_header
    echo -e "${YELLOW}🔧 Instalando clitools no PATH do usuário...${NC}"
    echo ""
    
    # Criar diretório ~/.local/bin se não existir
    if [ ! -d "$bin_dir" ]; then
        echo -e "${BLUE}📁 Criando diretório: $bin_dir${NC}"
        mkdir -p "$bin_dir"
    fi
    
    # Criar symlink
    if [ -L "$symlink_path" ]; then
        echo -e "${YELLOW}⚠️  Symlink já existe. Removendo o antigo...${NC}"
        rm "$symlink_path"
    fi
    
    echo -e "${BLUE}🔗 Criando symlink: $symlink_path -> $script_path${NC}"
    ln -s "$script_path" "$symlink_path"
    
    # Verificar se ~/.local/bin está no PATH
    if [[ ":$PATH:" != *":$bin_dir:"* ]]; then
        echo ""
        echo -e "${YELLOW}⚠️  ATENÇÃO: $bin_dir não está no seu PATH.${NC}"
        echo -e "${YELLOW}Para adicionar, execute um dos comandos abaixo:${NC}"
        echo ""
        echo -e "${CYAN}# Para Bash/Zsh (permanente):${NC}"
        echo -e "${GREEN}echo 'export PATH=\"\$HOME/.local/bin:\$PATH\"' >> ~/.bashrc${NC}"
        echo -e "${GREEN}echo 'export PATH=\"\$HOME/.local/bin:\$PATH\"' >> ~/.zshrc${NC}"
        echo ""
        echo -e "${CYAN}# Para sessão atual:${NC}"
        echo -e "${GREEN}export PATH=\"\$HOME/.local/bin:\$PATH\"${NC}"
        echo ""
    else
        echo -e "${GREEN}✅ $bin_dir já está no PATH.${NC}"
    fi
    
    echo ""
    echo -e "${GREEN}✅ Instalação concluída!${NC}"
    echo -e "${BLUE}💡 Agora você pode usar '${YELLOW}clitools${BLUE}' de qualquer lugar no terminal.${NC}"
    echo ""
}

# Função para desinstalar do PATH
uninstall_from_path() {
    local bin_dir="$HOME/.local/bin"
    local symlink_path="$bin_dir/clitools"
    
    show_header
    echo -e "${YELLOW}🗑️  Removendo clitools do PATH do usuário...${NC}"
    echo ""
    
    if [ -L "$symlink_path" ]; then
        echo -e "${BLUE}🔗 Removendo symlink: $symlink_path${NC}"
        rm "$symlink_path"
        echo -e "${GREEN}✅ Symlink removido com sucesso.${NC}"
    elif [ -f "$symlink_path" ]; then
        echo -e "${BLUE}📄 Removendo arquivo: $symlink_path${NC}"
        rm "$symlink_path"
        echo -e "${GREEN}✅ Arquivo removido com sucesso.${NC}"
    else
        echo -e "${YELLOW}⚠️  Nenhum symlink encontrado em $symlink_path${NC}"
    fi
    
    echo ""
    echo -e "${GREEN}✅ Desinstalação concluída!${NC}"
    echo ""
}

# Função para executar script específico
run_script() {
    local command="$1"
    shift
    local args="$@"
    
    case "$command" in
        "ts-comments")
            python3 "$SCRIPT_DIR/filter_ts_comments.py" $args
            ;;
        "ts-comments-adv")
            python3 "$SCRIPT_DIR/filter_ts_comments_advanced.py" $args
            ;;
        "count-lines")
            python3 "$SCRIPT_DIR/count_lines.py" $args
            ;;
        "diff-yaml")
            python3 "$SCRIPT_DIR/git_diff_yaml.py" $args
            ;;
        *)
            echo -e "${RED}❌ Comando não reconhecido: $command${NC}"
            echo -e "${YELLOW}💡 Use '$TOOL_NAME help' para ver os comandos disponíveis.${NC}"
            exit 1
            ;;
    esac
}

# Função principal
main() {
    # Verificar se há argumentos
    if [ $# -eq 0 ]; then
        show_help
        exit 0
    fi
    
    local command="$1"
    shift
    
    case "$command" in
        "help" | "-h" | "--help")
            show_help
            ;;
        "list" | "ls")
            list_scripts
            ;;
        "version" | "-v" | "--version")
            show_version
            ;;
        "install")
            install_to_path
            ;;
        "uninstall")
            uninstall_from_path
            ;;
        *)
            run_script "$command" "$@"
            ;;
    esac
}

# Executar função principal com todos os argumentos
main "$@"
