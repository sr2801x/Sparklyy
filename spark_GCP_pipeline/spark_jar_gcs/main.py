import os
os.environ["HADOOP_HOME"] = r"C:\hadoop"
os.environ["PATH"] += os.pathsep + r"C:\hadoop\bin"
from pyspark.sql import SparkSession
from pyspark.sql.functions import avg

SOURCE_BUCKET = "spark_gcs_jar"
TARGET_BUCKET = SOURCE_BUCKET  

JAR_PATH = "spark-jars/gcs-connector-hadoop3-latest.jar"
KEY_PATH = "json_key/gcs-key.json"

spark = SparkSession.builder \
    .appName("Local_GCStoGCS") \
    .master("local[*]") \
    .config("spark.jars", JAR_PATH) \
    .config("spark.hadoop.fs.gs.impl",
            "com.google.cloud.hadoop.fs.gcs.GoogleHadoopFileSystem") \
    .config("spark.hadoop.fs.AbstractFileSystem.gs.impl",
            "com.google.cloud.hadoop.fs.gcs.GoogleHadoopFS") \
    .config("spark.hadoop.google.cloud.auth.service.account.enable", "true") \
    .config("spark.hadoop.google.cloud.auth.service.account.json.keyfile", KEY_PATH) \
    .getOrCreate()

df = spark.read.csv(
    f"gs://{SOURCE_BUCKET}/employee.csv",
    header=True,
    inferSchema=True
)
print("Raw Data")
df.show()

result = df.groupBy("department") \
    .agg(avg("salary").alias("avg_salary"))
print("Aggregated Data")
result.show()

result.write \
    .mode("overwrite") \
    .option("header", True) \
    .csv(f"gs://{TARGET_BUCKET}/output/local_department_avg_salary")

print("Data successfully written")
spark.stop()