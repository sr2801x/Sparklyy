import os

from pyspark.sql import SparkSession
from pyspark.sql import functions as f
from pyspark.sql.types import StructType, StructField, StructField, StringType, DoubleType
os.environ["JAVA_HOME"] = r"C:\Users\HP\AppData\Local\Programs\Eclipse Adoptium\jdk-17.0.21.9-hotspot"
os.environ["PATH"] = os.environ["JAVA_HOME"] + r"\bin;" + os.environ["PATH"]


# we are taking blob as a source
AZ_ACCOUNT="sourceaccountcross"
AZ_CONTAINER="input-container"
AZ_KEY=os.environ["AZURE_STORAGE_KEY"]


# nd gcs as a target
GCS_BUCKET = "target_bucket_cross"
GCS_JAR= r"F:\learnpip\spark_GCS_BLOB\jars\gcs-connector-hadoop3-latest.jar"
KEY_PATH= r"F:\learnpip\spark_GCS_BLOB\json_key\gcs-key.json"


spark = SparkSession.builder \
    .appName("Blob_to_GCS") \
    .master("local[*]") \
    .config("spark.jars", GCS_JAR) \
    .config("spark.jars.packages", "org.apache.hadoop:hadoop-azure:3.3.4") \
    .config(
        f"spark.hadoop.fs.azure.account.key.{AZ_ACCOUNT}.blob.core.windows.net",
        AZ_KEY
    ) \
    .config(
        "spark.hadoop.fs.gs.impl",
        "com.google.cloud.hadoop.fs.gcs.GoogleHadoopFileSystem"
    ) \
    .config(
        "spark.hadoop.fs.AbstractFileSystem.gs.impl",
        "com.google.cloud.hadoop.fs.gcs.GoogleHadoopFS"
    ) \
    .config(
        "spark.hadoop.google.cloud.auth.service.account.enable",
        "true"
    ) \
    .config(
        "spark.hadoop.google.cloud.auth.service.account.json.keyfile",
        KEY_PATH
    ) \
    .config(
        "spark.hadoop.fs.gs.project.id",
        "YOUR_PROJECT_ID"
    ) \
    .config("spark.hadoop.fs.gs.block.size", "67108864") \
    .config("spark.hadoop.fs.gs.inputstream.inplace.seek.limit", "8388608") \
    .config("spark.hadoop.fs.gs.inputstream.min.range.request.size", "2097152") \
    .config("spark.hadoop.fs.gs.outputstream.buffer.size",
     "8388608") \
    .getOrCreate()

source = f"wasbs://{AZ_CONTAINER}@{AZ_ACCOUNT}.blob.core.windows.net"
target = f"gs://{GCS_BUCKET}/output/employee_avg_salary"


# Read from Blob
schema = StructType([
    StructField("employee_id", StringType(), True),
    StructField("name", StringType(), True),
    StructField("department", StringType(), True),
    StructField("salary", DoubleType(), True),
])
df = (
    spark.read
    .schema(schema)                      # CHANGED
    .option("header", True)
    .csv(f"{source}/employee.csv")
    .select("department", "salary")      # CHANGED: read only what we need
)

# Transform
df = df.filter(f.col("department").isNotNull() & f.col("salary").isNotNull() & (f.col("salary") > 0))

result = df.groupBy("department").agg(f.avg("salary").alias("avg_salary"))
#inspect the plan instead of running show() 
result.explain()
#CHANGED to Parquet, and coalesce to avoid many tiny files
result.coalesce(1).write.mode("overwrite").parquet(target)

# Write to GCS
print("Data successfully written to GCS")
spark.stop()





