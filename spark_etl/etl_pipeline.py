import os
os.environ["HADOOP_HOME"] = r"C:\hadoop"
os.environ["PATH"] += os.pathsep + r"C:\hadoop\bin"
from pyspark.sql import SparkSession
from pyspark.sql import functions as F

#config
JDBC_URL = "jdbc:mysql://localhost:3306/spark_demo"
DB_USER = os.getenv("DB_USER", "root")
DB_PASS = os.getenv("DB_PASS", "TSLc5009dAbm4")
JAR_PATH = os.path.abspath("jars/mysql-connector-j-9.2.0.jar") 

props = {
    "user": DB_USER,
    "password": DB_PASS,
    "driver": "com.mysql.cj.jdbc.Driver",
}

# spark session
spark = (
    SparkSession.builder
    .appName("customer_etl")
    .master("local[*]")              # use all CPU cores on your laptop
    .config("spark.jars", JAR_PATH)  # makes the MySQL driver available
    .getOrCreate()
)

# ---------- EXTRACT ----------
customers_df = spark.read.jdbc(JDBC_URL, "customers", properties=props)
orders_df = spark.read.jdbc(JDBC_URL, "orders", properties=props)

customers_df.printSchema()
customers_df.show(5)
# df rdd data set

# ---------- TRANSFORM ----------
# 1. Join: one row per customer-order
joined_df = customers_df.join(orders_df, on="customer_id", how="inner")#what if we have so many tables 

# 2. Remove rows containing nulls
clean_df = joined_df.dropna()   # drops any row with a null in ANY column # column k basis pe vo try

# 3. Filter 
final_df = clean_df.filter(F.col("order_status") == "COMPLETED")


#here action is triggered
final_df.show(5)
print("Rows after transform:", final_df.count())
# heavy-count for count we can first cache then count then show



# ---------- LOAD ----------
(
    final_df.write
     .mode("overwrite") #append
    .option("truncate", "true")   # empties the table instead of dropping it
    .jdbc(JDBC_URL, "customer_final", properties=props)
)

print("Load complete")
spark.stop()