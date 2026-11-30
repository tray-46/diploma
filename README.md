# Sky.pro diploma project
OB2 - Platform for content publishing

<details>
    <summary>Table of Content</summary>
    <ol>
        <li>
            <a href="#about-the-project">About the project</a>
        </li>
        <li>
          <a href="#getting-started">Getting started</a>
        </li>
        <li>
          <a href="#ci-cd">CI-CD</a>
        </li> 
    </ol>
</details>

## About the project
Diploma project for Python developer program.

### Build with
* [![Python](https://img.shields.io/badge/Python%20IDLE-3776AB?logo=python&logoColor=fff)](https://python.org/)
* [![PyCharm](https://img.shields.io/badge/PyCharm-000?logo=pycharm&logoColor=fff)](https://www.jetbrains.com/pycharm/)

## Getting started
To clone the repository use the following links:

* with HTTPS:
```
https://github.com/tray-46/diploma.git
```

* with SSH:  
```
git@github.com:tray-46/diploma.git
```

Install dependencies.
From `.env_example` create `.env` file and fill it with your environment settings.  
Create database with name specified in settings.  
The project uses a modified AbstractUser model. If you've already applied migrations to the database, 
you may need to roll back the migrations for the "auth" application.

### To run the application:  
In console open project directory and execute following command:
```
python manage.py runserver
```

#### Containerized:
You can run application in container by executing following command in project root directory
```
# --build - rebuild all images berore starting 
# -d - start app in detached mode
docker compose up --build -d
```
To show containers and they current status
```
docker compose ps 
```
For checking metrics and logs
```
# -f - stream logs in real time
docker compose logs -f 
```
For stoping application
```
docker compose stop
```
