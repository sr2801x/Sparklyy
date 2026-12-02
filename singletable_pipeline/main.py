import os
os.environ["HADOOP_HOME"] = r"C:\hadoop"
os.environ["PATH"] += os.pathsep + r"C:\hadoop\bin"

from pyspark.sql import SparkSession
from pyspark.sql import functions as F

JDBC_URL = "jdbc:mysql://localhost:3306/spark_demo?useSSL=false&allowPublicKeyRetrieval=true&serverTimezone=UTC"
JAR_PATH = os.path.abspath("jars/mysql-connector-j-9.2.0.jar")
props = {"user": "root", "password": "TSLc5009dAbm4", "driver": "com.mysql.cj.jdbc.Driver"}

spark = (SparkSession.builder.appName("simple_etl").master("local[*]")
         .config("spark.jars", JAR_PATH).getOrCreate())
spark.sparkContext.setLogLevel("ERROR")


df = spark.read.jdbc(JDBC_URL, "customer", properties=props)
#print("Raw rows:", df.count()) count is a expensive process
df.show()
#df.printSchema()

#tranformation
df = df.dropDuplicates().orderBy("customer_id")                              # remove duplicate rows
df = df.dropna(subset=["spend"])                                          # remove rows with any null
df = df.withColumn("name", F.initcap("name"))             # Ravi, not ravi
df = df.withColumn("city", F.initcap("city"))             # Mumbai, not mumbai
df = df.filter(F.col("spend") > 1000)                     # keep spend over 1000
#load
# print("Clean rows:", df.count())
df.show()


df.write.mode("overwrite").jdbc(JDBC_URL, "customers_clean", properties=props)
print("Load complete")

spark.stop()