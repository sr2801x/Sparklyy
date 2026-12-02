import os
from pyspark.sql import SparkSession
from pyspark.sql import functions as f
from pyspark.sql.types import StructType, StructField, StringType, DoubleType

os.environ["JAVA_HOME"] = r"C:\Users\HP\AppData\Local\Programs\Eclipse Adoptium\jdk-17.0.21.9-hotspot"
os.environ["PATH"] = os.environ["JAVA_HOME"] + r"\bin;" + os.environ["PATH"]

AZ_ACCOUNT = "demoadlsblob"
SRC_CONTAINER = "source"        # use your real container names
TGT_CONTAINER = "target"
AZ_KEY = os.environ["AZURE_STORAGE_KEY"]    # key of THIS account, not the old one
HADOOP_AZURE_VERSION = "3.4.1"              # must match the hadoop-client-api jar in your pyspark

spark = SparkSession.builder \
    .appName("ADLS_to_ADLS") \
    .master("local[*]") \
    .config("spark.jars.packages", f"org.apache.hadoop:hadoop-azure:{HADOOP_AZURE_VERSION}") \
    .config(f"spark.hadoop.fs.azure.account.key.{AZ_ACCOUNT}.dfs.core.windows.net", AZ_KEY) \
    .getOrCreate()

source = f"abfss://{SRC_CONTAINER}@{AZ_ACCOUNT}.dfs.core.windows.net"
target = f"abfss://{TGT_CONTAINER}@{AZ_ACCOUNT}.dfs.core.windows.net/output/employee_avg_salary"

schema = StructType([
    StructField("employee_id", StringType(), True),
    StructField("name", StringType(), True),
    StructField("department", StringType(), True),
    StructField("salary", DoubleType(), True),
])

df = (
    spark.read
    .schema(schema)
    .option("header", True)
    .csv(f"{source}/employee.csv")
    .select("department", "salary")
)

df = df.filter(f.col("department").isNotNull() & f.col("salary").isNotNull() & (f.col("salary") > 0))
result = df.groupBy("department").agg(f.avg("salary").alias("avg_salary"))

result.explain()
result.coalesce(1).write.mode("overwrite").parquet(target)

print("Data successfully written to ADLS target")
spark.stop()