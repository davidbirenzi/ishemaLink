@echo off
echo Setting up IshemaLink...

python --version

echo Creating virtual environment...
python -m venv venv

echo Activating virtual environment...
call venv\Scripts\activate

echo Installing dependencies...
pip install -r requirements.txt

if not exist .env (
    echo Creating .env file...
    copy .env.example .env
    echo Please edit .env with your configuration
)

if not exist logs mkdir logs

echo Running database migrations...
python manage.py migrate

echo Create superuser account:
python manage.py createsuperuser

echo Collecting static files...
python manage.py collectstatic --noinput

echo Setup complete!
echo.
echo To start the development server:
echo   python manage.py runserver
echo.
echo To start Celery worker:
echo   celery -A config worker --loglevel=info
echo.
echo Access the API documentation at:
echo   http://localhost:8000/api/docs/

pause
