# Courses API v2

API REST para gestión de cursos y categorías con autenticación JWT y AWS Cognito, desplegada en AWS.

---

## 🚀 Instalación local

```bash
# 1. Clonar repo
git clone <URL> && cd courses_api

# 2. Entorno virtual
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Linux/Mac

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Configurar variables
cp .env.example .env
# Edita .env con tus credenciales de MySQL y AWS

# 5. Ejecutar
python app.py
```

---

## 🐳 Docker

```bash
# Levantar todo (API + MySQL)
docker-compose up --build

# Detener
docker-compose down
```

---

## 📖 Swagger
```
http://localhost:5000/docs
```

---

## 🔐 Autenticación

### Fase 1 - JWT local
1. `POST /auth/register` → registra usuario, retorna token
2. `POST /auth/login` → retorna token JWT
3. En Swagger: botón **Authorize** → ingresa `Bearer <token>`
4. Ya puedes usar POST/PUT/DELETE de cursos

### Fase 2 - AWS Cognito
1. Configura `COGNITO_*` en `.env`
2. `POST /cognito/register` → crea usuario en Cognito
3. `POST /cognito/login` → retorna `access_token` de Cognito
4. `GET /cognito/courses` → lista cursos con token de Cognito

---

## 📌 Endpoints

### Auth JWT
| Método | Ruta | Descripción |
|--------|------|-------------|
| POST | `/auth/register` | Registrar usuario |
| POST | `/auth/login` | Login → token JWT |
| GET | `/auth/me` | Perfil (requiere JWT) |

### Auth Cognito
| Método | Ruta | Descripción |
|--------|------|-------------|
| POST | `/cognito/register` | Registrar en Cognito |
| POST | `/cognito/login` | Login Cognito → tokens |
| GET | `/cognito/courses` | Cursos (requiere token Cognito) |

### Cursos
| Método | Ruta | Auth | Descripción |
|--------|------|------|-------------|
| GET | `/courses` | No | Listar/filtrar |
| GET | `/courses/<id>` | No | Obtener por ID |
| POST | `/courses` | JWT | Crear curso |
| PUT | `/courses/<id>` | JWT | Actualizar curso |
| DELETE | `/courses/<id>` | JWT | Eliminar curso |

### Categorías
| Método | Ruta | Descripción |
|--------|------|-------------|
| POST | `/categories` | Crear categoría |
| GET | `/categories` | Listar categorías |

---

## ☁️ Despliegue AWS

### EC2 (Backend)
```bash
# En tu instancia EC2
sudo apt update && sudo apt install python3-pip -y
git clone <URL> && cd courses_api
pip install -r requirements.txt
cp .env.example .env  # configura con datos de RDS
python app.py
```

### RDS (MySQL)
- Crea instancia MySQL en RDS
- En `.env` pon el endpoint de RDS en `DB_HOST`
- Abre puerto 3306 en el Security Group para tu EC2

---

## 🌿 Git Workflow

```
main      → producción (PROD)
develop   → integración (DEV)
feature/jwt-auth
feature/cognito-auth
feature/deployment
feature/cicd-pipeline
```

```bash
git checkout -b feature/jwt-auth
git add . && git commit -m "feat: JWT authentication"
git checkout develop && git merge feature/jwt-auth
git checkout main && git merge develop
git push origin main  # dispara CI/CD PROD
git push origin develop  # dispara CI/CD DEV
```
