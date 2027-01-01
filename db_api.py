from psycopg2 import pool
import os
from dotenv import load_dotenv
import redis
import numpy as np

load_dotenv()

connection_pool = pool.ThreadedConnectionPool(
    minconn=2,
    maxconn=10,
    user=os.getenv("POSTGRES_USER"),
    password=os.getenv("POSTGRES_PASSWORD"),
    host="127.0.0.1", 
    port=5432
)

redis_pool = redis.ConnectionPool(host='localhost', port=6379)


# connection_pool.geconn()

def create_table():

    conn = connection_pool.getconn()

    try:

        with conn.cursor() as cur:

            cur.execute("""
            CREATE TABLE IF NOT EXISTS country_code ( 
                country_name varchar(64) PRIMARY KEY,
                country_code varchar(64)
                )
            """ )

            conn.commit()
            connection_pool.putconn(conn)
            return True

    except Exception as e:
        
        print(f"failed to create table : {e}")
        connection_pool.putconn(conn)
        return False


def add_items(items:list):

    conn = connection_pool.getconn()
    no_dup = []
    temp = set()

    for item in items:
        if item[0] in temp :
            pass
        else :
            no_dup.append(item)
            temp.add(item[0])

    try:

        command = """
        INSERT INTO country_code (country_name,country_code)
        values 
        """

        for item in no_dup:
            command += f" ('{str(item[0]).replace("'" , "''")}' , '{str(item[1]).replace("'","''")}'),"

        command = command[:-1] + """

        ON CONFLICT (country_name) DO UPDATE
        SET country_code = excluded.country_code
        """

        with conn.cursor() as curr:
            curr.execute(command[:-1]) # skip last ,
            conn.commit()

        connection_pool.putconn(conn)
        return True
        
    except Exception as e:

        print(f"failed to add items : {e}")
        connection_pool.putconn(conn)
        return False


def fetch_country_code(key):

    r = redis.Redis(connection_pool=redis_pool)

    temp = r.get(key)

    if temp:
        print("cache heat.")
        r.set(key , temp , ex=600)
        r.close()
        return temp


    conn = connection_pool.getconn()

    try:

        command = f"SELECT * FROM country_code WHERE country_name = '{key}'"

        with conn.cursor() as curr:

            curr.execute(command)
            fetch = curr.fetchall()

            connection_pool.putconn(conn)

            if len(fetch) > 0:

                r.set(key , fetch[0][1] , ex=600)
                redis_all = list(r.scan_iter("*"))
                
                if len(redis_all) > 10:
                    min = np.inf
                    rm_key = None
                    for key in redis_all:
                        if r.ttl(key) < min:
                            min = r.ttl(key)
                            rm_key = key
                    r.delete(rm_key)
                    r.close()
                    

                return fetch[0][1]
            
            else:
                r.close()
                return None


    except Exception as e:

        print(f"failed to fetch data : {e}")
        r.close()
        connection_pool.putconn(conn)
        return None
