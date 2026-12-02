# # 1. Start Spark (always the same)
# spark = SparkSession.builder.appName("etl").master("local[*]").config("spark.jars", JAR_PATH).getOrCreate()

# # 2. EXTRACT
# df = spark.read.jdbc(JDBC_URL, "customers", properties=props)

# # 3. TRANSFORM (the only part that changes)
# df = ...

# # 4. LOAD
# df.write.mode("overwrite").jdbc(JDBC_URL, "customers_clean", properties=props)

# # 5. Stop
# spark.stop()
# imports
import os
os.environ["HADOOP_HOME"] = r"C:\hadoop"
os.environ["PATH"] += os.pathsep + r"C:\hadoop\bin"

from pyspark.sql import SparkSession
from pyspark.sql import functions as f
# from pyspark.sql.types import (StructType,StructField,StringType, IntegerType,DoubleType,DateType,TimestampType,LongType,BooleanType)
import logging

# start session
source_url = "jdbc:mysql://localhost:3306/source_db"

source_properties ={
    "user":"root",
    "password":"TSLc5009dAbm4",
    "driver":"com.mysql.cj.jdbc.Driver"
}
JAR_PATH = os.path.abspath("jars/mysql-connector-j-9.2.0.jar")
sp = SparkSession.builder \
    .appName("DBS_DBT") \
    .config(
        "spark.driver.extraClassPath", JAR_PATH
    ) \
    .getOrCreate()


# extracts
df=sp.read.jdbc(url=source_url,table="customers",properties=source_properties)

# transforms
clean_df = df.filter(f.col("age") > 22)
clean_df=clean_df.dropDuplicates(["customer_id"])
final_df=clean_df.withColumn(
    "customer_name",
    f.trim(f.col("customer_name"))#will remove extra spaces from the name column
)


#target configuration
target_url = "jdbc:mysql://localhost:3306/target_db"
target_properties = {
    "user": "root",
    "password": "TSLc5009dAbm4",
    "driver": "com.mysql.cj.jdbc.Driver"
}

#data load
final_df.write.jdbc(
    url=target_url,
    table="customers_clean",
    mode="overwrite",
    properties=target_properties
)
sp.stop()