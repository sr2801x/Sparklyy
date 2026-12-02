import os
from dotenv import load_dotenv
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, trim, initcap, to_date
from pyspark.sql.types import StructType, StructField, IntegerType, StringType

load_dotenv()

# ---------- 1. Start Spark (the MySQL driver is downloaded automatically) ----------
spark = (
    SparkSession.builder
    .appName("File_to_MySQL_ETL")
    .master("local[*]")
    .config("spark.jars", "jars/mysql-connector-j-9.2.0.jar")
    .getOrCreate()
)
spark.sparkContext.setLogLevel("WARN")

# ---------- 2. EXTRACT: read the source file ----------
schema = StructType([
    StructField("id", IntegerType(), True),
    StructField("name", StringType(), True),
    StructField("age", IntegerType(), True),
    StructField("join_date", StringType(), True),
    StructField("city", StringType(), True),
])

raw_df = (
    spark.read
    .option("header", True)
    .option("mode", "PERMISSIVE")
    .schema(schema)
    .csv("data/customers.csv")
)
print("Rows read from source:", raw_df.count())
raw_df.show()

# ---------- 3. TRANSFORM: clean the data ----------
clean_df = (
    raw_df
    .dropDuplicates()                                          # remove duplicates
    .dropna(subset=["id"])                                     # id must not be null
    .withColumn("name", initcap(trim(col("name"))))            # remove spaces, Proper Case
    .withColumn("city", initcap(trim(col("city"))))
    .withColumn("join_date", to_date(col("join_date"), "dd/MM/yyyy"))  # text -> date
    .filter(col("age").isNull() | ((col("age") > 0) & (col("age") < 120)))  # remove outliers
)
print("Rows after cleaning:", clean_df.count())
clean_df.show()

# ---------- 4. LOAD: write to MySQL ----------
jdbc_url = (
    f"jdbc:mysql://{os.getenv('MYSQL_HOST')}:{os.getenv('MYSQL_PORT')}/"
    f"{os.getenv('MYSQL_DB')}?rewriteBatchedStatements=true"
)

(
    clean_df.write
    .format("jdbc")
    .option("url", jdbc_url)
    .option("dbtable", "customers")
    .option("user", os.getenv("MYSQL_USER"))
    .option("password", os.getenv("MYSQL_PASSWORD"))
    .option("driver", "com.mysql.cj.jdbc.Driver")
    .option("batchsize", 10000)
    .option("truncate", "true")     # keep table structure, clear old rows
    .mode("overwrite")              
    .save()
)
print("Data loaded into MySQL successfully")

spark.stop()