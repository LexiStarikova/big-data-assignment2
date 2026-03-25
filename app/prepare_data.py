from pyspark.sql import SparkSession

spark = SparkSession.builder \
    .appName('data preparation') \
    .master("local[*]") \
    .getOrCreate()

sc = spark.sparkContext

# each record is (hdfs_path, file_content)
rdd = sc.wholeTextFiles("/data/*.txt")

def process_file(record):
    path, content = record
    filename = path.split("/")[-1].replace(".txt", "")
    parts = filename.split("_", 1)
    doc_id = parts[0]
    doc_title = parts[1] if len(parts) > 1 else ""
    # newlines and tabs would break the tsv format
    clean_content = content.replace('\n', ' ').replace('\t', ' ')
    return f"{doc_id}\t{doc_title}\t{clean_content}"

# one partition so hadoop streaming reads a single contiguous file
rdd.map(process_file).coalesce(1).saveAsTextFile("/input/data")
