from pyspark.sql import SparkSession
from pyspark.sql.functions import avg


spark=SparkSession.builder \
      .appName("DataprocBigqueryPipeline") \
      .getOrCreate()


df=spark.read.csv(
    "gs://etl-dataproc-demo-bucket/employee.csv",
    header=True,
    inferSchema=True
)
print("Raw Data")

df.show()


result=df.groupBy("department") \
       .agg(avg("salary").alias("avg_salary"))

print("Aggregated Data")
result.show()


result.write.format("bigquery") \
        .option("table","dataproc_demo.department_avg_salary") \
        .option("temporaryGcsBucket","etl-dataproc-demo-bucket") \
        .mode("overwrite") \
        .save()

print("Data Successfully written to bigquery")