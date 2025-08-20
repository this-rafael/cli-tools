# Git Diff YAML - Exemplos de Uso

Este documento mostra exemplos de como usar o comando `diff-yaml` do clitools.

## Comandos Básicos

### 1. Listar branches disponíveis

```bash
./clitools.sh diff-yaml --list-branches
```

### 2. Comparar duas branches e mostrar no terminal

```bash
./clitools.sh diff-yaml main develop
./clitools.sh diff-yaml origin/main feature/nova-funcionalidade
```

### 3. Salvar resultado em arquivo YAML

```bash
./clitools.sh diff-yaml main develop --output alteracoes.yaml
./clitools.sh diff-yaml main develop -o relatorio-diff.yaml
```

### 4. Mostrar apenas resumo das alterações

```bash
./clitools.sh diff-yaml main develop --summary-only
./clitools.sh diff-yaml main develop -s
```

### 5. Especificar caminho do repositório

```bash
./clitools.sh diff-yaml main develop --repo-path /caminho/para/repo
./clitools.sh diff-yaml main develop -r ../outro-projeto
```

## Exemplo de Saída YAML

Quando você executa o comando, ele gera um arquivo YAML estruturado assim:

```yaml
comparacao:
  branch_base: main
  branch_comparacao: develop
  resumo: "3 arquivo(s) alterado(s), 45 inserção(ões)(+), 12 deleção(ões)(-)"

alteracoes:
  exemplo.js:
    path: "src/components/exemplo.js"
    status: "modificado"
    estatisticas:
      adicoes: 15
      remocoes: 3
      total_mudancas: 18
    alteracoes:
      - tipo: "adicao"
        linha: "  const novaFuncao = () => {"
        contexto: "@@ -45,6 +45,9 @@ function ComponenteExemplo() {"
      - tipo: "adicao"
        linha: "    console.log('Nova funcionalidade');"
        contexto: "@@ -45,6 +45,9 @@ function ComponenteExemplo() {"
      - tipo: "remocao"
        linha: "  // TODO: implementar funcionalidade"
        contexto: "@@ -50,3 +50,0 @@ function ComponenteExemplo() {"

  novo-arquivo.ts:
    path: "src/types/novo-arquivo.ts"
    status: "novo_arquivo"
    estatisticas:
      adicoes: 30
      remocoes: 0
      total_mudancas: 30
    alteracoes:
      - tipo: "adicao"
        linha: "export interface NovoTipo {"
        contexto: "@@ -0,0 +1,30 @@"

  arquivo-removido.md:
    path: "docs/arquivo-removido.md"
    status: "arquivo_deletado"
    estatisticas:
      adicoes: 0
      remocoes: 9
      total_mudancas: 9
    alteracoes:
      - tipo: "remocao"
        linha: "# Documentação antiga"
        contexto: "@@ -1,9 +0,0 @@"
```

## Status dos Arquivos

O campo `status` pode ter os seguintes valores:

- `modificado`: Arquivo existente que foi alterado
- `novo_arquivo`: Arquivo que foi criado na branch de comparação
- `arquivo_deletado`: Arquivo que foi removido na branch de comparação

## Tipos de Alterações

O campo `tipo` nas alterações pode ser:

- `adicao`: Linha que foi adicionada (prefixo `+` no git diff)
- `remocao`: Linha que foi removida (prefixo `-` no git diff)

## Casos de Uso

### 1. Code Review

Use para gerar um relatório estruturado das mudanças antes de um merge:

```bash
./clitools.sh diff-yaml main feature/PR-123 --output review-PR-123.yaml
```

### 2. Release Notes

Gere um resumo das alterações entre releases:

```bash
./clitools.sh diff-yaml v1.0.0 v1.1.0 --summary-only
```

### 3. Análise de Mudanças

Salve um arquivo YAML para análise posterior ou integração com outras ferramentas:

```bash
./clitools.sh diff-yaml main develop --output mudancas-$(date +%Y%m%d).yaml
```

### 4. CI/CD Integration

Use em pipelines para documentar alterações automaticamente:

```bash
./clitools.sh diff-yaml origin/main HEAD --output artifacts/build-changes.yaml
```

## Integração com Outras Ferramentas

### Processamento com jq (via conversão JSON)

```bash
# Converter YAML para JSON e extrair apenas nomes dos arquivos
./clitools.sh diff-yaml main develop | python3 -c "
import yaml, json, sys
data = yaml.safe_load(sys.stdin)
print(json.dumps(list(data['alteracoes'].keys()), indent=2))
"
```

### Análise com Python

```python
import yaml

# Carregar arquivo de diff
with open('alteracoes.yaml', 'r') as f:
    diff_data = yaml.safe_load(f)

# Analisar estatísticas
total_files = len(diff_data['alteracoes'])
total_additions = sum(
    file_info['estatisticas']['adicoes']
    for file_info in diff_data['alteracoes'].values()
)

print(f"Total de arquivos: {total_files}")
print(f"Total de adições: {total_additions}")
```
