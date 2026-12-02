from pyspark.sql import SparkSession
from pyspark.sql.functions import avg

BUCKET = "gcs_gcs_same_bucket"

spark = SparkSession.builder \
    .appName("GCStoGCS_SameBucket") \
    .getOrCreate()


df = spark.read.csv(
    f"gs://{BUCKET}/employee.csv",
    header=True,
    inferSchema=True
)
print("Raw Data")
df.show()


result = df.groupBy("department") \
    .agg(avg("salary").alias("avg_salary"))
print("Aggregated Data")
result.show()

#output folder
result.write \
    .mode("overwrite") \
    .option("header", True) \
    .csv(f"gs://{BUCKET}/output/department_avg_salary")

print("Done")