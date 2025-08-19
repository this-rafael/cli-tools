# Como Adicionar Novos Scripts ao CliTools

Este guia explica como estender o CliTools com novos scripts e comandos.

## 📁 Estrutura do Projeto

```
cli-tools/
├── clitools.sh              # Script principal (porta de entrada)
├── scripts/                 # Diretório com todos os scripts
│   ├── filter_ts_comments.py
│   ├── filter_ts_comments_advanced.py
│   └── count_lines.py       # Exemplo de script adicional
├── README.md
└── EXTENDING.md            # Este arquivo
```

## 🔧 Adicionando um Novo Script

### Passo 1: Criar o Script

1. Crie seu script Python no diretório `scripts/`
2. Torne-o executável: `chmod +x scripts/seu_script.py`
3. Use o shebang: `#!/usr/bin/env python3`

**Exemplo de estrutura básica:**

```python
#!/usr/bin/env python3
"""
Descrição do seu script.
"""

import argparse
import sys

def main():
    parser = argparse.ArgumentParser(description='Descrição do script')
    parser.add_argument('--option', help='Opção de exemplo')

    args = parser.parse_args()

    # Lógica do seu script aqui
    print("Hello from your script!")

if __name__ == "__main__":
    main()
```

### Passo 2: Registrar no CliTools

Edite o arquivo `clitools.sh` para adicionar seu novo comando:

#### 2.1 Adicionar na função `show_help()`:

Encontre a seção com os outros comandos e adicione:

```bash
"seu_script")
    echo -e "  ${GREEN}seu-comando${NC}         Descrição do seu comando"
    ;;
```

#### 2.2 Adicionar na função `run_script()`:

Encontre a seção com os outros comandos e adicione:

```bash
"seu-comando")
    python3 "$SCRIPT_DIR/seu_script.py" $args
    ;;
```

#### 2.3 Adicionar exemplo na ajuda:

Na seção de exemplos, adicione:

```bash
echo -e "  ${CYAN}$TOOL_NAME seu-comando --option${NC}        # Descrição do exemplo"
```

### Passo 3: Testar

```bash
# Teste o comando
clitools seu-comando --help

# Verifique se aparece na lista
clitools help
clitools list
```

## 📝 Exemplo Prático: Script count-lines

Vamos ver como o script `count_lines.py` foi adicionado:

### Script criado: `scripts/count_lines.py`

Um script que conta linhas de código em arquivos Python.

### Modificações no `clitools.sh`:

1. **Na função `show_help()`:**

```bash
"count_lines")
    echo -e "  ${GREEN}count-lines${NC}         Conta linhas de código em arquivos Python"
    ;;
```

2. **Na função `run_script()`:**

```bash
"count-lines")
    python3 "$SCRIPT_DIR/count_lines.py" $args
    ;;
```

3. **Nos exemplos:**

```bash
echo -e "  ${CYAN}$TOOL_NAME count-lines --recursive${NC}        # Conta linhas de código Python"
```

### Resultado:

```bash
# Agora funciona:
clitools count-lines --help
clitools count-lines /path/to/directory --recursive
```

## 🎯 Convenções e Boas Práticas

### Nomenclatura:

- **Nome do arquivo:** `snake_case.py` (ex: `analyze_code.py`)
- **Comando no CLI:** `kebab-case` (ex: `analyze-code`)

### Estrutura do Script:

1. **Shebang:** `#!/usr/bin/env python3`
2. **Docstring:** Descrição clara do que o script faz
3. **Imports:** Organize as importações
4. **Argparse:** Use argparse para argumentos de linha de comando
5. **Função main():** Lógica principal em uma função main()
6. **Error handling:** Trate erros adequadamente

### Exemplo de template:

```python
#!/usr/bin/env python3
"""
Template para novos scripts do CliTools.
[Descreva aqui o que seu script faz]
"""

import argparse
import sys
import os
from typing import List, Optional

def seu_funcao_principal():
    """Função que implementa a lógica principal."""
    pass

def main():
    """Função principal do script."""
    parser = argparse.ArgumentParser(
        description='Descrição detalhada do script'
    )

    # Argumentos posicionais
    parser.add_argument(
        'input',
        help='Descrição do argumento obrigatório'
    )

    # Argumentos opcionais
    parser.add_argument(
        '--option',
        default='default_value',
        help='Descrição da opção'
    )

    parser.add_argument(
        '--flag',
        action='store_true',
        help='Descrição da flag booleana'
    )

    args = parser.parse_args()

    try:
        # Implementar lógica aqui
        resultado = seu_funcao_principal()
        print(f"✅ Sucesso: {resultado}")

    except Exception as e:
        print(f"❌ Erro: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
```

## 🔄 Auto-detecção (Futuro)

O CliTools já detecta automaticamente novos scripts na pasta `scripts/`, mas você precisa registrar manualmente o comando para uma melhor experiência do usuário.

Para uma detecção totalmente automática, seria necessário:

1. Convenção de metadados nos scripts (docstrings especiais)
2. Parsing automático dos comandos
3. Mapeamento automático de nomes

## 🧪 Scripts de Teste

Considere criar scripts de teste para validar sua funcionalidade:

```bash
# Criar um script de teste
touch scripts/test_seu_script.py

# Ou usar o sistema de testes existente
./test_scripts.sh
```

## 📚 Recursos Úteis

- **Python argparse:** https://docs.python.org/3/library/argparse.html
- **Shell scripting:** https://tldp.org/LDP/Bash-Beginners-Guide/html/
- **Convenções Python:** https://pep8.org/

## 🐛 Troubleshooting

### Script não aparece no `clitools list`:

- Verifique se está no diretório `scripts/`
- Verifique se tem extensão `.py`
- Verifique permissões de execução

### Comando não funciona:

- Verifique se foi registrado em `clitools.sh`
- Verifique a sintaxe do shell script
- Teste manualmente: `python3 scripts/seu_script.py`

### Erro de PATH:

- Reinstale: `clitools install`
- Verifique: `echo $PATH | grep .local/bin`
