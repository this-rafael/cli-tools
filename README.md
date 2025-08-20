# CliTools - Ferramentas CLI Personalizadas

Este repositório contém um conjunto de ferramentas CLI para análise e processamento de código, com foco em arquivos TypeScript/JavaScript.

## 🚀 Instalação Rápida

```bash
# Clone ou baixe o repositório
cd cli-tools

# Instale globalmente (adiciona ao PATH)
./clitools.sh install

# Agora use de qualquer lugar
clitools help
```

## 📋 Porta de Entrada: `clitools.sh`

O script `clitools.sh` serve como porta de entrada unificada para todas as ferramentas disponíveis.

### Comandos principais:

```bash
clitools help                    # Mostra ajuda completa
clitools list                    # Lista todos os scripts disponíveis
clitools version                 # Informações da versão
clitools install                 # Instala no PATH do usuário
clitools uninstall               # Remove do PATH do usuário
```

### Ferramentas disponíveis:

```bash
clitools ts-comments             # Filtro básico de comentários TS
clitools ts-comments-adv         # Filtro avançado de comentários TS
```

## Scripts Disponíveis

### 1. `ts-comments` (Versão Simples)

Script básico que executa `git diff` e filtra arquivos `.ts` e `.tsx` que tiveram linhas de comentário (`//`) adicionadas.

**Uso:**

```bash
clitools ts-comments
```

**Características:**

- Analisa apenas arquivos TypeScript (.ts, .tsx)
- Procura por linhas adicionadas com comentários de linha (`//`)
- Interface simples e direta

### 2. `ts-comments-adv` (Versão Avançada)

Script mais robusto com opções adicionais e maior flexibilidade.

**Uso básico:**

```bash
clitools ts-comments-adv
```

**Opções disponíveis:**

````bash
# Analisa arquivos staged (preparados para commit)
clitools ts-comments-adv --staged

# Compara com um commit específico
clitools ts-comments-adv --commit HEAD~1

# Mostra os comentários específicos adicionados
clitools ts-comments-adv --detailed

**Opções disponíveis:**

```bash
# Analisa arquivos staged (preparados para commit)
clitools ts-comments-adv --staged

# Compara com um commit específico
clitools ts-comments-adv --commit HEAD~1

# 🆕 Compara com origin/develop (mais comum)
clitools ts-comments-adv --origin-develop

# 🆕 Compara com origin/main
clitools ts-comments-adv --origin-main

# 🆕 Compara com qualquer branch
clitools ts-comments-adv --branch feature/nova-funcionalidade

# Mostra os comentários específicos adicionados
clitools ts-comments-adv --detailed

# Inclui arquivos JavaScript (.js, .jsx) além dos TypeScript
clitools ts-comments-adv --include-js

# Combinando opções
clitools ts-comments-adv --origin-develop --detailed --include-js
````

### 🌟 Novos Recursos: Comparação com Branches

A versão avançada agora suporta comparação direta com branches remotas:

```bash
# Shortcuts convenientes
clitools ts-comments-adv --origin-develop     # Compara com origin/develop
clitools ts-comments-adv --origin-main        # Compara com origin/main

# Comparação genérica
clitools ts-comments-adv --branch origin/develop
clitools ts-comments-adv --branch main
clitools ts-comments-adv --branch feature/xyz
```

**Funcionalidades incluídas:**

- ✅ **Fetch automático** de branches remotas
- ✅ **Validação** de existência da branch
- ✅ **Shortcuts** para branches comuns (origin/develop, origin/main)
- ✅ **Listagem** de branches disponíveis em caso de erro

## Funcionalidades

### O que os scripts fazem:

1. **Verificam se o diretório é um repositório git**
2. **Executam git diff** (ou variações conforme parâmetros)
3. **Analisam cada arquivo modificado/criado**
4. **Filtram apenas arquivos TypeScript/JavaScript**
5. **Identificam linhas adicionadas com comentários**
6. **Retornam uma lista dos arquivos que atendem aos critérios**

### Padrão de comentário detectado:

Os scripts procuram por linhas que:

- Começam com `+` (indicando adição no diff)
- Contêm `//` seguido de algum texto (comentário não vazio)

Exemplos de comentários detectados:

```typescript
+ // TODO: Implementar validação
+ const value = 42; // Valor padrão
+ // FIXME: Bug conhecido aqui
```

## Exemplos de Uso

### Cenário 1: Desenvolvimento diário

```bash
# Após fazer mudanças, verificar quais arquivos TS têm novos comentários
./filter_ts_comments.py
```

### Cenário 2: Antes de um commit

```bash
# Verificar arquivos staged com comentários adicionados
./filter_ts_comments_advanced.py --staged --detailed
```

### Cenário 3: Revisão de código

```bash
# Comparar com commit anterior e ver comentários específicos
./filter_ts_comments_advanced.py --commit HEAD~1 --detailed
```

### Cenário 4: Projeto misto TS/JS

```bash
# Incluir arquivos JavaScript na análise
./filter_ts_comments_advanced.py --include-js --detailed
```

## Saída Esperada

### Exemplo de saída básica:

```
🔍 Analisando git diff para arquivos TypeScript com comentários adicionados...
📊 Executando git diff...
🔎 Analisando arquivos TypeScript...

✅ Encontrados 2 arquivo(s) TypeScript com comentários adicionados:
============================================================
📝 src/components/Button.tsx
📝 src/utils/validation.ts
============================================================
```

### Exemplo de saída detalhada:

```
✅ Encontrados 2 arquivo(s) com comentários adicionados:
============================================================
📝 src/components/Button.tsx
   💬 // TODO: Adicionar props para tamanho
   💬 // Componente reutilizável

📝 src/utils/validation.ts
   💬 // FIXME: Melhorar performance desta função
============================================================
```

## Requisitos

- Python 3.6+
- Git instalado e disponível no PATH
- Estar em um diretório que seja um repositório git

## Instalação

1. Clone ou baixe os scripts
2. Torne-os executáveis:
   ```bash
   chmod +x filter_ts_comments.py
   chmod +x filter_ts_comments_advanced.py
   ```
3. Execute a partir do diretório do seu projeto git

## Limitações

- Detecta apenas comentários de linha (`//`), não comentários de bloco (`/* */`)
- Analisa apenas arquivos com extensões específicas (.ts, .tsx, .js, .jsx)
- Funciona apenas em repositórios git

## Casos de Uso

Este script é útil para:

- **Code review**: Identificar arquivos que receberam documentação
- **Refatoração**: Verificar onde foram adicionados TODOs ou FIXMEs
- **Controle de qualidade**: Garantir que mudanças importantes foram documentadas
- **Relatórios**: Gerar listas de arquivos com nova documentação
