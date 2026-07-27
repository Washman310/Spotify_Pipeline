# Final Project

import os
import json
import pandas as pd
import numpy as np
from airflow import DAG
from airflow.operators.python_operator import PythonOperator
from airflow.operators.bash_operator import BashOperator
from airflow.operators.dummy_operator import DummyOperator
from airflow.utils.trigger_rule import TriggerRule
from datetime import datetime, timedelta


# define the default arguments
default_args = {
    'owner': 'data_engineer',
    'start_date': datetime(2024, 7, 15),
    'retries': 1,
    'retry_delay': timedelta(minutes=5)
}

# define the DAG
with DAG('process-import-dag-V2', default_args=default_args, schedule_interval='@daily') as dag:

    process_spotify_task = BashOperator(task_id='process_spotify', bash_command='python3 /home/project/running_files/scripts/clean_spotify_V3.py')
    process_albums_task = BashOperator(task_id='process_albums', bash_command='python3 /home/project/running_files/scripts/clean_topalbums_V2.py')
    process_billboard_task = BashOperator(task_id='process_billboard', bash_command='python3 /home/project/running_files/scripts/clean_billboard_V3.py')
    load_data_task = BashOperator(task_id='load_postgres', bash_command='python3 /home/project/running_files/scripts/load_to_postgres_V3.py')
    end_task = DummyOperator(task_id='END', trigger_rule=TriggerRule.ALL_DONE)

    # specify order in which to process tasks
    process_spotify_task >> process_albums_task >> process_billboard_task >> load_data_task >> end_task
