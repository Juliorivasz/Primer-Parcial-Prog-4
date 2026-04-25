# 🍔 FoodStore API & Dashboard

Este proyecto es la resolución del **Parcial 1 de Programación 4** (Tecnicatura Universitaria en Programación a Distancia - UTN).

FoodStore es un sistema integral de gestión gastronómica que permite administrar un catálogo de productos, ingredientes y categorías de forma eficiente. El proyecto consta de una API REST construida con Python (FastAPI) y un panel administrativo desarrollado en React (TypeScript).

---

## 🎥 Demo en Vivo

Aquí puedes ver la presentación completa del proyecto, incluyendo el recorrido por el código, la arquitectura y una demostración funcional de la interfaz:

[![Video Presentación](https://img.shields.io/badge/YouTube-Video_Presentación-FF0000?style=for-the-badge&logo=youtube)](AQUÍ_PEGA_TU_LINK_DE_YOUTUBE)

> **Nota:** Reemplaza `AQUÍ_PEGA_TU_LINK_DE_YOUTUBE` con el enlace real de tu video (por ejemplo: `https://youtu.be/...`).

---

## 🛠️ Tecnologías Utilizadas

### Backend (El Corazón de la API)
- **Python 3.10+**
- **FastAPI**: Framework moderno y rápido para construir APIs.
- **SQLModel**: ORM basado en Pydantic y SQLAlchemy para interactuar con la base de datos.
- **PostgreSQL**: Motor de base de datos relacional.
- **Uvicorn**: Servidor ASGI de alto rendimiento.

### Frontend (Experiencia de Usuario)
- **React 18** + **Vite**
- **TypeScript**: Para garantizar la seguridad de tipos y mejorar la escalabilidad.
- **TanStack Query (React Query)**: Para la gestión del Server State (caché, sincronización de datos).
- **Tailwind CSS**: Para un diseño limpio, moderno y responsivo.
- **React Router DOM**: Para la navegación entre módulos.

---

## 🗄️ Modelado de Datos

El sistema implementa un diseño relacional avanzado basado en el "Dominio 2 - Catálogo de Productos":
- **Categorías (1:N):** Jerarquía auto-referencial que soporta categorías padre/hijo.
- **Productos & Categorías (N:N):** Relación gestionada a través de una tabla intermedia con el campo `es_principal` para designar la categoría primaria frente a etiquetas adicionales.
- **Productos & Ingredientes (N:N):** Tabla intermedia que incluye el atributo `es_removible` para personalizar los pedidos de los clientes.

---

## 🚀 Cómo Ejecutar el Proyecto Localmente

### Prerrequisitos
- Python 3.10 o superior
- Node.js 18 o superior
- PostgreSQL corriendo localmente

### 1. Configurar y levantar el Backend

```bash
# Entrar a la carpeta del backend
cd backend

# Crear entorno virtual e instalar dependencias
python -m venv .venv
source .venv/Scripts/activate  # En Windows
pip install -r requirements.txt

# Poblar la base de datos con datos de prueba
python populate_db.py

# Iniciar el servidor
python main.py
```
*El backend quedará corriendo en `http://localhost:8000`*

### 2. Configurar y levantar el Frontend

```bash
# Abrir otra terminal y entrar a la carpeta del frontend
cd frontend

# Instalar dependencias
npm install

# Iniciar el entorno de desarrollo
npm run dev
```
*El frontend quedará corriendo en `http://localhost:5173`*

---

## 👨‍💻 Autor
Proyecto desarrollado para la cátedra de Programación 4.
