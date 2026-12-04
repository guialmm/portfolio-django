#!/bin/bash
# Rodado pela Vercel (build @vercel/static-build) antes do deploy: instala
# as dependências e gera os arquivos estáticos em staticfiles/, que o
# vercel.json serve direto (sem passar pela function Python do Django).
pip install --break-system-packages -r requirements.txt
python manage.py collectstatic --noinput

# Banco: aplica migrations e, só no primeiro deploy do conteúdo, carrega o content.py.
# Usa o DATABASE_URL configurado na Vercel; sem ele (build local), não mexe em banco nenhum.
if [ -n "$DATABASE_URL" ]; then
  python manage.py migrate --noinput
  python manage.py sync_portfolio --prune --if-empty
  # Acesso ao /admin: com DJANGO_SUPERUSER_USERNAME/EMAIL/PASSWORD na Vercel, cria o
  # superusuário uma vez (se já existir, o comando falha e o build segue).
  if [ -n "$DJANGO_SUPERUSER_PASSWORD" ]; then
    python manage.py createsuperuser --noinput || echo "superusuário já existe"
  fi
else
  echo "DATABASE_URL não definido no build: pulando migrate e sync_portfolio"
fi
