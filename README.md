# KHOABYTE

Plataforma web independente para pesquisa e organização de informações públicas (OSINT).

## Requisitos
- Debian ou outra distribuição Linux
- Python 3.10+
- Acesso à internet para consultas externas
- Chave Gemini opcional para habilitar o chat de IA

## Instalação
```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip
cd KHOABYTE
python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
cp .env.example .env
```

Edite `.env` e informe suas chaves novas do Google AI Studio em `GEMINI_API_KEYS`, separadas por vírgula. O KHOABYTE alterna entre as chaves e tenta a próxima quando uma falha. Também aceita a variável antiga `GEMINI_API_KEY` para uso com apenas uma chave.

Exemplo (use suas próprias chaves; não copie valores de exemplo):
```env
GEMINI_API_KEYS=CHAVE_1,CHAVE_2,CHAVE_3
GEMINI_MODEL=gemini-2.5-flash
```
As chaves ficam somente no backend; não as coloque no frontend nem compartilhe o arquivo `.env`. Se uma chave já foi exposta, revogue-a no Google AI Studio e gere outra antes de usar.

## Executar
```bash
chmod +x run.sh
./run.sh
```
Abra http://127.0.0.1:8000. Documentação da API: http://127.0.0.1:8000/docs.

## Módulos
- Domínios: DNS, RDAP e certificados públicos via crt.sh.
- IPs: dados de alocação RDAP para IPs públicos.
- GitHub: perfil e metadados de repositórios públicos.
- Case Board: casos e evidências locais em SQLite.
- Gemini: análise de contexto fornecido pelo usuário.
- Reports: exportação JSON de casos.

## Limites e uso responsável
KHOABYTE consulta fontes públicas e não realiza varredura de portas, exploração, acesso a contas, coleta de credenciais ou identificação invasiva de pessoas. Os resultados podem ser incompletos, estar desatualizados ou depender da disponibilidade de terceiros. Use a plataforma para ativos próprios, pesquisas autorizadas e finalidades legítimas.

## Segurança antes de publicar
Esta versão é para uso local. Antes de expor o serviço na internet, implemente autenticação, autorização, rate limiting, proteção CSRF conforme o modelo de sessão, logs, gestão segura de segredos, política de retenção e revisão de segurança.
