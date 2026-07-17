#!/bin/bash
set -e

P="/opt/Perarasu.app"
BP="8028"
FP="3028"
DB="Perarasu-db"

echo "=== Setup dirs ==="
mkdir -p $P/{backend,frontend,logs}
chmod -R 755 $P

echo "=== DB ==="
pg_isready
PGPASSWORD=postgres createdb -U postgres -h localhost "$DB" 2>/dev/null || echo "DB exists"

echo "=== Backend .env ==="
cat > $P/backend/.env << 'EOF'
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/Perarasu-db
SECRET_KEY=perarasu-prod-secret-8a7f3c2e
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
ALGORITHM=HS256
EOF

echo "=== Backend venv + deps ==="
cd $P/backend
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip -q
pip install -r requirements.txt

echo "=== Migrations ==="
source $P/backend/venv/bin/activate
cd $P/backend
python3 -m alembic upgrade head 2>&1 || echo "migrations note"

echo "=== Build frontend ==="
cd $P/frontend
npm install
npx vite build

echo "=== Start services ==="
fuser -k $BP/tcp 2>/dev/null || true
fuser -k $FP/tcp 2>/dev/null || true
sleep 1
npm install -g serve 2>/dev/null || true
pm2 delete perarasu-backend perarasu-frontend 2>/dev/null || true

cd $P/backend
pm2 start "$P/backend/venv/bin/python3 -m uvicorn app.main:app --host 0.0.0.0 --port $BP" --name perarasu-backend

cd $P/frontend
pm2 start "npx serve dist -l $FP --single" --name perarasu-frontend

pm2 save 2>/dev/null || true
sleep 4

echo ""
echo "=== VERIFY ==="
echo "Backend: $(curl -s -o /dev/null -w '%{http_code}' http://localhost:$BP/docs)"
echo "Frontend: $(curl -s -o /dev/null -w '%{http_code}' http://localhost:$FP/)"
echo ""
echo "=== DONE ==="
echo "Frontend:  http://68.178.168.196:$FP"
echo "Backend:   http://68.178.168.196:$BP"
echo "API Docs:  http://68.178.168.196:$BP/docs"
pm2 list
