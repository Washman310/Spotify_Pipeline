# Spotify Data Engineering Pipeline

---

## Topics

Machine Learning • Python • Data Science • Artificial Intelligence • scikit-learn • Hugging Face Transformers • Natural Language Processing • DistilBERT • Sentiment Analysis • Evolutionary Algorithms • Hyperparameter Optimization • Decision Trees • Ensemble Learning • Explainable AI • LIME • Classification • Feature Engineering • Predictive Modeling • Jupyter Notebook • Portfolio Project

An end-to-end data engineering pipeline that automates the collection, transformation, storage, and analysis of Spotify music data.

This project integrates the Spotify Web API with external music datasets to build a centralized PostgreSQL database for querying and analyzing music trends. The pipeline is orchestrated using Apache Airflow, containerized with Docker, and exposed through a Flask API for downstream analytics.

## To run this project yourself, follow the directions listed out in the Documentation.pdf file in the repo!

---

### Pipeline Architecture:

<img width="1536" height="1024" alt="Final Project Architecture Pipeline" src="https://github.com/user-attachments/assets/e708a682-4d02-41a3-89bf-4da0aa7672c3" />

---

### Database Entity Relationship Diagram (ERD):

<img width="1384" height="1312" alt="image" src="https://github.com/user-attachments/assets/f322167b-a988-4172-b5c0-18cf52102c1c" />

---

## Overview

The pipeline performs the complete ETL workflow:

1. Extract music metadata from the Spotify Web API.
2. Import supplementary Billboard and Top Album datasets.
3. Clean and normalize all datasets.
4. Load processed data into PostgreSQL.
5. Expose analytical queries through a Flask REST API.
6. Analyze data using Jupyter Notebook.

---

## Features

- Spotify Web API integration
- Automated ETL pipeline
- Apache Airflow workflow orchestration
- PostgreSQL relational database
- Docker containerization
- Flask REST API
- Jupyter Notebook analytics
- Data normalization and validation
- Multi-source dataset integration

---

## Technologies

- Python
- Spotify Web API
- Pandas
- PostgreSQL
- Apache Airflow
- Docker
- Flask
- SQL
- Jupyter Notebook

---

## Project Structure

```
Spotify_Pipeline/

├── api_scripts/
│   ├── API_requests.ipynb
│   └── api_setup.py
│
├── raw_data/
│   ├── Billboard Dataset
│   └── Top Albums Dataset
│
├── scripts/
│   ├── Data Cleaning
│   ├── Database Loading
│   └── Spotify Processing
│
├── Docker/
│   ├── Dockerfile
│   ├── docker-compose.yml
│   └── requirements.txt
│
├── Documentation.pdf
├── Spotify ERD.pdf
└── automate_clean_ingest.py
```

---

## Pipeline Workflow

The pipeline automatically:

- Retrieves Spotify artist, album, and track data
- Imports external chart datasets
- Cleans and transforms all records
- Loads normalized data into PostgreSQL
- Makes data available through a Flask API
- Supports interactive analysis using Jupyter Notebook

---

## Data Sources

- Spotify Web API
- Billboard Top 200 Charts
- Historical Top Album Sales datasets

---

## Database

Processed datasets are stored in PostgreSQL using a normalized relational schema.

The included ERD illustrates the relationships between:

- Songs
- Artists
- Albums
- Billboard Rankings
- Album Sales

---

## Documentation

Additional project documentation is available in:

- Documentation.pdf
- Spotify ERD.pdf

These documents describe the project architecture, database schema, data transformations, and implementation details.

---

## Future Improvements

- Incremental data ingestion
- Automated testing
- CI/CD deployment
- Cloud hosting (AWS/GCP/Azure)
- Interactive dashboards
- Data quality monitoring
- Pipeline logging and alerting

---

## License

MIT License
