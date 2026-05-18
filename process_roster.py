from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    col, to_timestamp, lit, concat_ws, expr, 
    split, when, array_remove
)

def create_spark_session():
    return SparkSession.builder \
        .appName("IntelliRoster_Standardization") \
        .config("spark.sql.legacy.timeParserPolicy", "CORRECTED") \
        .getOrCreate()

def process_client_a(spark):
    """
    Client A Schema: emp_no, shift_start_time, duration_hrs, role, notes
    """
    df = spark.read.csv("data/client_a_roster.csv", header=True)

    # 1. Map simple columns
    df = df.withColumn("employee_id", col("emp_no")) \
           .withColumn("location", lit("Client A - Main Hospital"))
    
    # 2. Parse Dates (Format: DD-MM-YYYY HH:MM)
    df = df.withColumn("start_datetime", expr("try_to_timestamp(shift_start_time, 'dd-MM-yyyy HH:mm')"))
    # 3. Handle the messy duration column (some are strings like 'eight hours', some are null)
    # Cast to integer. Spark automatically turns invalid strings into NULL.
    # If NULL, we default to an 8-hour shift.
    df = df.withColumn("duration_int", expr("try_cast(duration_hrs as int)"))
    df = df.withColumn("duration_int", when(col("duration_int").isNull(), 8).otherwise(col("duration_int")))
    
    # 4. Calculate end_datetime using Spark SQL Interval expression
    df = df.withColumn("end_datetime", expr("start_datetime + make_interval(0,0,0,0, duration_int, 0, 0)"))
    
    # 5. Transform notes into an array of tags (split by comma, though we only have single notes here)
    # If role is null, tag it as 'NEEDS_ROLE'
    df = df.withColumn("tags", split(col("notes"), ","))
    df = df.withColumn("role", when(col("role").isNull(), "UNASSIGNED").otherwise(col("role")))

    # Select only the standardized columns
    return df.select("employee_id", "start_datetime", "end_datetime", "role", "location", "tags")

def process_client_b(spark):
    """
    Client B Schema: EmployeeID, Date, Start, End, JobTitle
    """
    df = spark.read.csv("data/client_b_roster.csv", header=True)

    # 1. Map columns and cast types
    df = df.withColumn("employee_id", concat_ws("-", lit("EMP"), col("EmployeeID"))) \
           .withColumn("role", col("JobTitle")) \
           .withColumn("location", lit("Client B - Retail Warehouse"))
    
    # 2. Parse Dates (Client B separated Date and Time. Format: MM/DD/YY)
    df = df.withColumn("start_datetime", expr("try_to_timestamp(concat_ws(' ', Date, Start), 'MM/dd/yy HH:mm')"))
    df = df.withColumn("end_datetime", expr("try_to_timestamp(concat_ws(' ', Date, End), 'MM/dd/yy HH:mm')"))
    
    # 3. Empty tags for Client B, but we must match the array<string> schema
    df = df.withColumn("tags", array_remove(split(lit(""), ","), ""))

    return df.select("employee_id", "start_datetime", "end_datetime", "role", "location", "tags")

def main():
    print("Initializing Spark Session...")
    spark = create_spark_session()
    spark.sparkContext.setLogLevel("WARN")

    print("Processing Client A...")
    df_a = process_client_a(spark)

    print("Processing Client B...")
    df_b = process_client_b(spark)

    # Union both dataframes together (Appending them)
    print("Merging Datasets...")
    unified_df = df_a.unionByName(df_b)

    # Data Quality Check: Filter out rows where start_datetime failed to parse
    valid_df = unified_df.filter(col("start_datetime").isNotNull())
    invalid_df = unified_df.filter(col("start_datetime").isNull())

    print(f"Standardized {valid_df.count()} valid records.")
    print(f"Discarded {invalid_df.count()} invalid records.")

    # Show a snippet of the standardized data
    print("\n--- STANDARDIZED ROSTER DATA ---")
    valid_df.show(10, truncate=False)
    
    # Save the output as Parquet (A highly optimized format used with Spark)
    valid_df.write.mode("overwrite").parquet("data/standardized_roster.parquet")
    print("Saved standardized data to data/standardized_roster.parquet")

    spark.stop()

if __name__ == "__main__":
    main()