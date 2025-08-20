# Exemplos de Uso - Comparação com Branches

Este documento mostra exemplos práticos de como usar o `ts-comments-adv` para comparar com diferentes branches.

## 🌟 Novos Recursos Adicionados

### Opções de Branch

- `--branch <nome>` - Compara com qualquer branch específica
- `--origin-develop` - Shortcut para `--branch origin/develop`
- `--origin-main` - Shortcut para `--branch origin/main`

## 📋 Exemplos Práticos

### 1. Comparar com origin/develop (mais comum)

```bash
# Método direto
clitools ts-comments-adv --branch origin/develop

# Usando shortcut
clitools ts-comments-adv --origin-develop

# Com detalhes dos comentários
clitools ts-comments-adv --origin-develop --detailed
```

### 2. Comparar com origin/main

```bash
# Método direto
clitools ts-comments-adv --branch origin/main

# Usando shortcut
clitools ts-comments-adv --origin-main --detailed
```

### 3. Comparar com branch local

```bash
# Comparar com branch local
clitools ts-comments-adv --branch develop
clitools ts-comments-adv --branch feature/nova-funcionalidade
```

### 4. Comparar com commit específico

```bash
# Comparar com commit anterior
clitools ts-comments-adv --commit HEAD~1

# Comparar com commit específico
clitools ts-comments-adv --commit abc123def

# Comparar com tag
clitools ts-comments-adv --commit v1.0.0
```

### 5. Incluindo arquivos JavaScript

```bash
# Incluir .js e .jsx na análise
clitools ts-comments-adv --origin-develop --include-js --detailed
```

## 🔍 Casos de Uso Reais

### Scenario 1: Review antes de merge para develop

```bash
# Ver quais arquivos TS receberam comentários comparado ao develop
clitools ts-comments-adv --origin-develop --detailed
```

### Scenario 2: Verificar trabalho desde último deploy

```bash
# Comparar com tag de produção
clitools ts-comments-adv --commit v2.1.0 --detailed --include-js
```

### Scenario 3: Review de feature branch

```bash
# Comparar feature branch com main
git checkout feature/nova-funcionalidade
clitools ts-comments-adv --origin-main --detailed
```

## ⚠️ Validações Automáticas

O script inclui várias validações:

1. **Verifica se a branch existe**

   - Se for branch remota (ex: origin/develop), tenta fazer fetch automaticamente
   - Mostra branches disponíveis se não encontrar

2. **Evita opções conflitantes**

   - Não permite usar --staged e --branch juntos
   - Mostra erro claro se múltiplas opções forem especificadas

3. **Fetch automático**
   - Para branches remotas, executa `git fetch` automaticamente
   - Continua mesmo se o fetch falhar (usando cache local)

## 📊 Exemplo de Saída

```bash
$ clitools ts-comments-adv --origin-develop --detailed

🔍 Analisando git diff para arquivos com comentários adicionados...
🔄 Fazendo fetch do remote 'origin'...
📊 Executando git diff origin/develop...
🔎 Analisando arquivos .ts/.tsx...

✅ Encontrados 3 arquivo(s) com comentários adicionados:
============================================================
📝 src/components/UserProfile.tsx
   💬 // TODO: Adicionar validação de email
   💬 // FIXME: Performance issue com renderização

📝 src/utils/validation.ts
   💬 // Função para validar CPF brasileiro
   💬 // Baseada no algoritmo oficial da Receita Federal

📝 src/hooks/useAuth.ts
   💬 // Hook customizado para gerenciar autenticação
============================================================
```

## 🚀 Fluxo de Trabalho Recomendado

### Para desenvolvimento diário:

```bash
# 1. Antes de commit - verificar arquivos staged
clitools ts-comments-adv --staged --detailed

# 2. Comparar com develop antes de push
clitools ts-comments-adv --origin-develop --detailed

# 3. Review final antes de criar PR
clitools ts-comments-adv --origin-main --include-js --detailed
```

### Para code review:

```bash
# Revisar branch de feature específica
git checkout feature/branch-name
clitools ts-comments-adv --origin-develop --detailed
```

## 💡 Dicas

1. **Use shortcuts**: `--origin-develop` é mais rápido que `--branch origin/develop`
2. **Sempre use --detailed**: Para ver exatamente quais comentários foram adicionados
3. **Inclua JS quando necessário**: Use `--include-js` em projetos mistos
4. **Fetch manual se necessário**: Se o fetch automático falhar, rode `git fetch origin` manualmente
