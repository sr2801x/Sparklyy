import os
os.environ["JAVA_HOME"] = r"C:\Users\HP\AppData\Local\Programs\Eclipse Adoptium\jdk-17.0.21.9-hotspot"
os.environ["PATH"] = os.environ["JAVA_HOME"] + r"\bin;" + os.environ["PATH"]

from pyspark.sql import SparkSession
from pyspark.sql.functions import avg

ACCOUNT   = "sparkblobcross"
CONTAINER_S = "input-container"
CONTAINER_T = "output-container"

KEY = os.environ["AZURE_STORAGE_KEY"]


spark = SparkSession.builder \
    .appName("Local_Blob") \
    .master("local[*]") \
    .config("spark.jars.packages",
            "org.apache.hadoop:hadoop-azure:3.3.4") \
    .config(f"spark.hadoop.fs.azure.account.key.{ACCOUNT}.blob.core.windows.net", KEY) \
    .getOrCreate()

base_s = f"wasbs://{CONTAINER_S}@{ACCOUNT}.blob.core.windows.net"
base_t = f"wasbs://{CONTAINER_T}@{ACCOUNT}.blob.core.windows.net"


df = spark.read.csv(f"{base_s}/employee.csv", header=True, inferSchema=True)
print("Raw Data")
df.show()


result = df.groupBy("department").agg(avg("salary").alias("avg_salary"))
print("Aggregated Data")
result.show()


result.write.mode("overwrite").option("header", True) \
    .csv(f"{base_t}/department_avg_salary")

print("Data successfully written to blob")
spark.stop()