# Automação de Download de Relatório - Pajucara Praia

Script Python para automatizar o processo de login, acesso ao relatório e download de arquivo XLSX do sistema Pajucara Praia.

## 📋 Pré-requisitos

- Python 3.7 ou superior
- Google Chrome instalado
- ChromeDriver (será instalado automaticamente pelo Selenium)

## 🚀 Instalação

1. Instale as dependências:
```bash
pip install -r requirements.txt
```

## ⚙️ Configuração

As configurações estão no arquivo `.env`:

- **USERNAME_LOGIN**: Usuário para login
- **PASSWORD_LOGIN**: Senha para login
- **DATA_INICIAL**: Data inicial do filtro (formato: DD/MM/YYYY)
- **DATA_FINAL**: Data final do filtro (formato: DD/MM/YYYY)
- **DOWNLOAD_DIR**: Diretório onde o arquivo será salvo (deixe vazio para usar o diretório atual)

## 📖 Como usar

Execute o script:
```bash
python download_relatorio.py
```

O script irá:
1. Fazer login no sistema
2. Acessar a página de relatórios
3. Filtrar pelo período especificado
4. Baixar o arquivo XLSX

## 📁 Estrutura do Projeto

```
webspotvscode/
├── download_relatorio.py  # Script principal
├── .env                   # Configurações (variáveis de ambiente)
├── requirements.txt       # Dependências Python
└── README.md             # Este arquivo
```

## 🔧 Solução de Problemas

- **ChromeDriver não encontrado**: O Selenium 4+ instala automaticamente o driver. Se houver problemas, baixe manualmente do site oficial do ChromeDriver.
- **Timeout ou elementos não encontrados**: Aumente os tempos de espera no código ou verifique se os XPaths ainda são válidos.
- **Download não inicia**: Verifique as permissões da pasta de download.

## 📝 Observações

- O script usa os XPaths fornecidos. Se a estrutura da página mudar, será necessário atualizar os XPaths no código.
- Por padrão, o navegador abre visualmente. Para executar em segundo plano, descomente a linha `chrome_options.add_argument('--headless')` no código.
