FROM python:3.9
WORKDIR /app
COPY . .
RUN pip install -r requirements.txt
CMD ["python", "app.py"]

# This Dockerfile creates a lightweight container to run a Python project.
# It starts with the official Python 3.9 image as the base (so Python is pre-installed).
# WORKDIR /app sets the working directory inside the container to /app.
# COPY . . copies all the project files from your computer into the /app folder of the container.
# RUN pip install -r requirements.txt installs all the Python libraries your project needs,
# which are listed in the requirements.txt file.
# Finally, CMD ["python", "app.py"] tells Docker to run the app.py file with Python
# when the container starts.
# In short: this file packs your Python project into a portable box (container)
# so it can run anywhere without worrying about system differences.
