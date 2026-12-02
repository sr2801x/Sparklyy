from pyspark.sql import SparkSession
from pyspark.sql.functions import avg

SOURCE_BUCKET = "source-7s"
TARGET_BUCKET = "target-7s"

spark = SparkSession.builder \
    .appName("GCStoGCS_DiffBucket") \
    .getOrCreate()

# Source: GCS bucket 1 (CSV)
df = spark.read.csv(
    f"gs://{SOURCE_BUCKET}/employee.csv",
    header=True,
    inferSchema=True
)
print("Raw Data")
df.show()

# Transformation
result = df.groupBy("department") \
    .agg(avg("salary").alias("avg_salary"))
print("Aggregated Data")
result.show()

# Target: GCS bucket 2 (CSV)
result.write \
    .mode("overwrite") \
    .option("header", True) \
    .csv(f"gs://{TARGET_BUCKET}/output/department_avg_salary")

print("Data successfully written to different bucket")