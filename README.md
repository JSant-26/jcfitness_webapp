# JCFitness Web Application

Aplicación web para la gestión de gimnasios desarrollada con Django y MySQL, con una arquitectura multi-inquilino.

## Requisitos Previos

- Python 3.10+
- MySQL o MariaDB
- Git

## Instrucciones de Instalación Local

1.  **Clonar el repositorio:**
    ```bash
    git clone [URL_DE_TU_REPO]
    cd jcfitness_webapp
    ```

2.  **Configurar el Entorno Virtual:**
    ```bash
    python -m venv venv
    source venv/bin/activate
    ```

3.  **Instalar dependencias:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Configurar la Base de Datos:**
    *   Asegúrate de que tu servidor MySQL/MariaDB esté en ejecución.
    *   Crea un archivo `.env` en la raíz del proyecto basándote en el archivo `.env.example`. Rellena las credenciales de tu base de datos.
    *   Crea una base de datos vacía (ej. `jcfitness_db`).

5.  **Importar la Base de Datos:**
    *   Ejecuta el siguiente comando para importar la estructura, los datos, y los procedimientos almacenados:
        ```bash
        mysql -u [TU_USUARIO] -p jcfitness_db < database_dump.sql
        ```
    *   Luego, inicia sesión en MySQL (`mysql -u [TU_USUARIO] -p`) y ejecuta el script de los triggers:
        ```sql
        USE jcfitness_db;
        SOURCE triggers.sql;
        ```

6.  **Aplicar Migraciones de Django:**
    (Aunque ya están en el dump, es una buena práctica para asegurar la sincronización).
    ```bash
    python manage.py migrate
    ```

7.  **Crear un Superusuario:**
    ```bash
    python manage.py createsuperuser
    ```

8.  **Ejecutar el Servidor:**
    ```bash
    python manage.py runserver
    ```
    La aplicación estará disponible en `http://127.0.0.1:8000/`.

## Credenciales de Acceso de Prueba

-   **Superusuario:** El que creaste en el paso 7. Acceso en `/admin/`.
-   **Usuario Dueño de Gimnasio:**
    -   **Usuario:** `jhoncamargo`
    -   **Contraseña:** `[LA_CONTRASEÑA_QUE_LE_PUSISTE]`
    -   Acceso en `/accounts/login/`.

## Información del Proyecto

-   **Versión del lenguaje:** Python 3.13
-   **Motor de base de datos:** MariaDB (Compatible con MySQL)
