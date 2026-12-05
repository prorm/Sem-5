"""Step-through animated SVG simulators.

Each simulator is declared as data (nodes, edges, groups, steps). Python renders a fully
labelled static SVG (that is also the print/PDF state); guide JS animates it from the JSON
steps embedded beside it. Coordinates are node centres in SVG user units.
"""
from html import escape as esc
import json, math, re

def N(id, x, y, label, role, kind='box', w=118, h=54):
    return dict(id=id, x=x, y=y, w=w, h=h, label=label, role=role, kind=kind)

def E(id, a, b, cls='', via=None, label=''):
    return dict(id=id, a=a, b=b, cls=cls, via=via or [], label=label)

def G(id, x, y, w, h, label, cls='stage'):
    return dict(id=id, x=x, y=y, w=w, h=h, label=label, cls=cls)

def S(c, on=(), flow=(), show=(), mark=None, label=None):
    return dict(c=c, on=list(on), flow=list(flow), show=list(show), mark=mark or {}, label=label or {})

SIMS = {}

# ---------------------------------------------------------------- CI51 · Spark cluster
SIMS['cluster'] = dict(
    title='Spark application on a cluster', w=720, h=340,
    intro='Press ▶ Play or Step → to follow one application from spark-submit to the result.',
    nodes=[
        N('submit', 70, 170, 'spark-submit\napp.py --master yarn', 'You package the application and submit it with a master URL. This starts the driver.', 'io', 112, 56),
        N('driver', 240, 170, 'Driver program\nSparkSession / SparkContext\nDAGScheduler · TaskScheduler', '[2M role] Runs main(), builds the DAG, splits it into stages and tasks, schedules tasks on executors and collects results.', 'driver', 172, 86),
        N('cm', 510, 55, 'Cluster manager\nStandalone · YARN · Kubernetes', '[2M role] Allocates resources only: decides where executors (CPU + memory) are launched. It does NOT schedule tasks.', 'manager', 190, 56),
        N('ex1', 430, 200, 'Worker 1 · Executor\ntasks + cached partitions', '[2M role] A JVM process on a worker node: runs one task per partition and keeps cached RDD partitions in memory/disk.', 'exec', 160, 60),
        N('ex2', 620, 200, 'Worker 2 · Executor\ntasks + cached partitions', 'Executors run in parallel; more executors and partitions = more parallelism.', 'exec', 160, 60),
        N('store', 525, 305, 'HDFS / S3 · input partitions', 'Distributed storage. Executors read the input splits close to where they run (data locality).', 'store', 210, 40),
    ],
    edges=[
        E('e_sub', 'submit', 'driver'),
        E('e_req', 'driver', 'cm', via=[(240, 55)], label='request executors'),
        E('e_l1', 'cm', 'ex1', label=''), E('e_l2', 'cm', 'ex2'),
        E('e_t1', 'driver', 'ex1'), E('e_t2', 'driver', 'ex2', via=[(330, 128), (620, 128)]),
        E('e_r1', 'store', 'ex1', 'data'), E('e_r2', 'store', 'ex2', 'data'),
        E('e_b1', 'ex1', 'driver', 'back', via=[(430, 252), (250, 252)]),
        E('e_b2', 'ex2', 'driver', 'back', via=[(620, 264), (230, 264)]),
    ],
    steps=[
        S('① spark-submit launches the application with a master URL (local, spark://, yarn, k8s://).', on=['submit'], flow=['e_sub']),
        S('② The driver starts: main() runs and a SparkSession / SparkContext is created.', on=['driver']),
        S('③ The driver asks the cluster manager for executors (cores + memory).', on=['driver', 'cm'], flow=['e_req']),
        S('④ The cluster manager launches executor JVMs on worker nodes; they register with the driver.', on=['cm', 'ex1', 'ex2'], flow=['e_l1', 'e_l2']),
        S('⑤ An action creates a job: DAGScheduler cuts stages, TaskScheduler sends one task per partition.', on=['driver', 'ex1', 'ex2'], flow=['e_t1', 'e_t2']),
        S('⑥ Executors read their input partitions from HDFS/S3 and may cache them for reuse.', on=['store', 'ex1', 'ex2'], flow=['e_r1', 'e_r2']),
        S('⑦ Task results and status flow back to the driver, which returns the action\'s result.', on=['ex1', 'ex2', 'driver'], flow=['e_b1', 'e_b2']),
    ])

# ---------------------------------------------------------------- CI51 · Lazy DAG + stage splitter
_dag_nodes = []
for row, y in ((0, 110), (1, 222)):
    for col, x, name, role in ((0, 80, 'textFile', 'RDD 1 – created by sc.textFile("logs.txt", 2). Recorded lazily; the file is read only when an action runs.'),
                               (1, 210, 'filter', 'RDD 2 – narrow dependency: partition P{r} needs only parent partition P{r}.'),
                               (2, 340, 'map', 'RDD 3 – narrow dependency; pipelined with filter inside the same task.'),
                               (3, 548, 'reduceByKey', 'RDD 4 – WIDE dependency: needs records of a key from every parent partition → shuffle → new stage.')):
        _dag_nodes.append(N(f'{name[:2]}{row}', x, y, f'{name}\nP{row}', role.replace('{r}', str(row)), 'rdd', 104, 46))
SIMS['dag'] = dict(
    title='Lazy evaluation → DAG → stages → tasks', w=760, h=330,
    intro='Nothing has run yet. Step through the transformations, then press ⚡ Trigger collect().',
    nodes=_dag_nodes + [N('drv', 690, 166, 'Driver\ncollect()', 'The action returns all result records to the driver. Use take(n) for previews on big data.', 'driver', 100, 60)],
    groups=[G('st1', 18, 66, 386, 204, 'STAGE 1 · narrow ops pipelined (1 task / partition)'),
            G('st2', 480, 66, 136, 204, 'STAGE 2')],
    deco=[dict(id='cut', type='line', x1=442, y1=52, x2=442, y2=292, label='SHUFFLE')],
    texts=[dict(x=380, y=30, t='lines = sc.textFile(…) → errors = lines.filter(…) → pairs = errors.map(…) → counts = pairs.reduceByKey(add) → counts.collect()')],
    edges=[E('a0', 'te0', 'fi0'), E('a1', 'te1', 'fi1'), E('b0', 'fi0', 'ma0'), E('b1', 'fi1', 'ma1'),
           E('s00', 'ma0', 're0', 'shuffle'), E('s01', 'ma0', 're1', 'shuffle'), E('s10', 'ma1', 're0', 'shuffle'), E('s11', 'ma1', 're1', 'shuffle'),
           E('r0', 're0', 'drv'), E('r1', 're1', 'drv')],
    jumps=[dict(label='⚡ Trigger collect()', at=4, play=True)],
    steps=[
        S('① lines = sc.textFile("logs.txt", 2): an RDD with 2 partitions is only RECORDED in the lineage. No data is read (lazy).', on=['te0', 'te1'], show=['te0', 'te1']),
        S('② errors = lines.filter(…): a new immutable RDD. Narrow dependency P0→P0, P1→P1. Still nothing runs.', on=['fi0', 'fi1'], show=['fi0', 'fi1', 'a0', 'a1']),
        S('③ pairs = errors.map(…): another narrow dependency. The DAG keeps growing — still zero work done.', on=['ma0', 'ma1'], show=['ma0', 'ma1', 'b0', 'b1']),
        S('④ counts = pairs.reduceByKey(add): a WIDE dependency — each output partition needs a key\'s records from every input partition.', on=['re0', 're1'], show=['re0', 're1', 's00', 's01', 's10', 's11']),
        S('⑤ counts.collect() is an ACTION → the DAGScheduler turns the lineage into a job and cuts it into 2 stages at the shuffle boundary.', on=['drv'], show=['drv', 'r0', 'r1', 'st1', 'st2', 'cut']),
        S('⑥ Stage 1 runs: one task per partition pipelines textFile → filter → map record-by-record in memory.', on=['te0', 'fi0', 'ma0', 'te1', 'fi1', 'ma1'], flow=['a0', 'b0', 'a1', 'b1'], mark={k: 'run' for k in ('te0', 'fi0', 'ma0', 'te1', 'fi1', 'ma1')}),
        S('⑦ Shuffle: map outputs are written by key and fetched across the network by the reduce tasks — the expensive step.', on=['ma0', 'ma1', 're0', 're1'], flow=['s00', 's01', 's10', 's11']),
        S('⑧ Stage 2 runs: two reduce tasks add up the counts per key.', on=['re0', 're1'], mark={'re0': 'run', 're1': 'run'}),
        S('⑨ Results return to the driver: [(\'disk\', 3), (\'net\', 1)]. Only now was logs.txt actually read.', on=['drv'], flow=['r0', 'r1'], mark={'drv': 'run'}),
        S('⑩ Fault! The executor holding map P1 crashes — that partition is lost.', on=['ma1'], mark={'ma1': 'lost'}),
        S('⑪ Spark recomputes ONLY P1 from its lineage (textFile P1 → filter → map). No replication of intermediate data needed.', on=['te1', 'fi1', 'ma1'], flow=['a1', 'b1'], mark={'ma1': 'run'}),
    ])

# ---------------------------------------------------------------- CI51 · Shared variables
SIMS['shared'] = dict(
    title='Broadcast variables vs accumulators', w=720, h=330,
    intro='Choose a chapter: Broadcast (driver → executors) or Accumulator (executors → driver).',
    nodes=[
        N('driver', 115, 150, 'Driver\nlookup = {IN: India, US: USA}', 'Owns the original lookup map and the accumulator. Only the driver can read accumulator.value.', 'driver', 170, 64),
        N('accv', 115, 268, 'bad.value = 0', 'Accumulator value as seen by the driver after tasks finish.', 'acc', 150, 40),
        N('ex1', 440, 60, 'Executor 1\ntasks T1–T3', 'Runs tasks for its partitions. Reads lookup.value locally after the broadcast.', 'exec', 160, 54),
        N('ex2', 440, 165, 'Executor 2\ntasks T4–T6', 'Runs tasks for its partitions.', 'exec', 160, 54),
        N('ex3', 440, 270, 'Executor 3\ntasks T7–T9', 'Runs tasks for its partitions.', 'exec', 160, 54),
        N('bv1', 630, 60, 'lookup ✓ cached', 'Read-only broadcast copy: ONE per executor, shared by all its tasks.', 'bcast', 118, 36),
        N('bv2', 630, 165, 'lookup ✓ cached', 'Read-only broadcast copy.', 'bcast', 118, 36),
        N('bv3', 630, 270, 'lookup ✓ cached', 'Read-only broadcast copy.', 'bcast', 118, 36),
    ],
    edges=[E('b1', 'driver', 'ex1', 'bcast'), E('b2', 'driver', 'ex2', 'bcast'), E('b3', 'driver', 'ex3', 'bcast'),
           E('c1', 'ex1', 'accv', 'back', via=[(300, 60), (300, 262)]), E('c3', 'ex3', 'accv', 'back')],
    jumps=[dict(label='Broadcast', at=0), dict(label='Accumulator', at=3)],
    steps=[
        S('Broadcast ①: the driver holds a lookup table. Without broadcast it is shipped inside EVERY task closure (9 tasks = 9 copies).', on=['driver']),
        S('Broadcast ②: sc.broadcast(lookup) sends it ONCE per executor (BitTorrent-like) and caches it read-only.', on=['ex1', 'ex2', 'ex3'], flow=['b1', 'b2', 'b3'], show=['bv1', 'bv2', 'bv3']),
        S('Broadcast ③: every task reads lookup.value locally — less network traffic; enables map-side (broadcast) joins.', on=['bv1', 'bv2', 'bv3']),
        S('Accumulator ①: bad = sc.accumulator(0) — an add-only counter owned by the driver.', on=['driver', 'accv'], show=['accv']),
        S('Accumulator ②: tasks on executors 1 and 3 meet malformed code "XX" and call bad.add(1). Tasks cannot read the total.', on=['ex1', 'ex3'], mark={'ex1': 'warn', 'ex3': 'warn'}),
        S('Accumulator ③: partial updates merge at the driver when tasks finish → bad.value = 2.', on=['accv'], flow=['c1', 'c3'], label={'accv': 'bad.value = 2'}),
        S('Accumulator ④: only the driver reads bad.value. Update inside an action (foreach) for exactly-once counts.', on=['accv', 'driver']),
    ])

# ---------------------------------------------------------------- CI51 · Spark SQL / Catalyst
SIMS['catalyst'] = dict(
    title='Spark SQL architecture: from query to RDD tasks', w=760, h=320,
    intro='Follow one query through the Catalyst optimizer and Tungsten execution.',
    nodes=[
        N('api', 75, 130, 'SQL query /\nDataFrame API', 'spark.sql("…") and df.groupBy(…) produce the SAME logical plan — choose whichever is clearer.', 'io'),
        N('unres', 215, 130, 'Unresolved\nlogical plan', 'Parsed tree: table and column names not yet checked.', 'plan'),
        N('anal', 355, 130, 'Analysis', 'Resolves names/types using the Catalog (temp views, Hive metastore). Errors like "column not found" appear here.', 'plan'),
        N('logi', 495, 130, 'Optimized\nlogical plan', 'Rule-based optimization: predicate pushdown, column pruning, constant folding.', 'plan'),
        N('phys', 645, 130, 'Physical\nplans', 'Candidate strategies, e.g. broadcast-hash join vs sort-merge join.', 'plan'),
        N('cost', 645, 258, 'Cost model →\nselected plan', 'Chooses the cheapest physical plan using statistics.', 'plan'),
        N('code', 480, 258, 'Tungsten\ncode generation', 'Whole-stage code generation compiles operators into JVM bytecode; off-heap binary rows.', 'exec'),
        N('rdd', 315, 258, 'RDD tasks on\nexecutors', 'The physical plan finally runs as RDD stages/tasks.', 'exec'),
        N('out', 140, 258, 'Result\nDataFrame → show()', 'Results are DataFrames; an action (show/collect/write) triggers execution.', 'io'),
        N('src', 215, 36, 'Sources: Parquet · CSV · JSON · JDBC · Hive', 'Data sources plug into the same engine; Parquet supports column pruning and predicate pushdown.', 'store', 280, 34),
        N('cat', 495, 36, 'Catalog / Hive metastore', 'Holds table names, schemas and locations. enableHiveSupport() connects it to Hive.', 'store', 200, 34),
    ],
    edges=[E('e1', 'api', 'unres'), E('e2', 'unres', 'anal'), E('e3', 'anal', 'logi'), E('e4', 'logi', 'phys'),
           E('e5', 'phys', 'cost'), E('e6', 'cost', 'code'), E('e7', 'code', 'rdd'), E('e8', 'rdd', 'out'),
           E('ecat', 'cat', 'anal', 'data', via=[(355, 36)]), E('esrc', 'src', 'unres', 'data')],
    steps=[
        S('① You write spark.sql("SELECT dept, AVG(age) FROM emp WHERE age > 30 GROUP BY dept") — or the DataFrame equivalent.', on=['api']),
        S('② The parser builds an unresolved logical plan (names only) on top of the registered source.', on=['unres', 'src'], flow=['e1', 'esrc']),
        S('③ Analysis resolves emp, dept, age against the Catalog / Hive metastore and checks types.', on=['anal', 'cat'], flow=['e2', 'ecat']),
        S('④ Logical optimization pushes "age > 30" down to the Parquet reader and prunes unused columns.', on=['logi'], flow=['e3']),
        S('⑤ Physical planning generates candidate execution strategies.', on=['phys'], flow=['e4']),
        S('⑥ The cost model selects the cheapest physical plan.', on=['cost'], flow=['e5']),
        S('⑦ Tungsten whole-stage code generation compiles the plan into fast JVM bytecode.', on=['code'], flow=['e6']),
        S('⑧ The plan executes as RDD tasks on executors…', on=['rdd'], flow=['e7']),
        S('⑨ …and the action returns a result DataFrame. SparkSession was the entry point for every step.', on=['out'], flow=['e8']),
    ])

# ---------------------------------------------------------------- CI51 · Classic Spark Streaming
SIMS['dstream'] = dict(
    title='Spark Streaming (DStreams): micro-batch architecture', w=760, h=340,
    intro='Watch live records become batches (RDDs) every 5 seconds — then survive a failure.',
    nodes=[
        N('src', 72, 170, 'Sources\nKafka · Flume\nsockets · files', 'Input sources. Kafka and file sources can replay data after failure.', 'io', 112, 84),
        N('ssc', 232, 50, 'StreamingContext\nbatch interval = 5 s', 'Entry point: StreamingContext(sc, 5). Defines the batch interval and starts the job scheduler.', 'driver', 160, 46),
        N('recv', 232, 170, 'Receiver\n(on an executor)', 'A long-running task that ingests records and stores them as replicated blocks in executor memory.', 'exec', 128, 60),
        N('b1', 398, 105, 'batch 0–5 s\nRDD · 2 errors', 'One batch interval of data = one RDD.', 'rdd', 120, 44),
        N('b2', 398, 170, 'batch 5–10 s\nRDD · 4 errors', 'The next RDD in the DStream.', 'rdd', 120, 44),
        N('b3', 398, 235, 'batch 10–15 s\nRDD · 1 error', 'DStream = continuous sequence of RDDs.', 'rdd', 120, 44),
        N('engine', 565, 170, 'Spark engine\nmap · reduceByKey\nwindow / state ops', 'Each batch is processed as a normal Spark job using DStream transformations.', 'exec', 132, 84),
        N('sink', 700, 170, 'Sinks\nHDFS · DB\ndashboards', 'Output operations: pprint(), saveAsTextFiles(), foreachRDD().', 'io', 104, 84),
        N('chk', 565, 300, 'Checkpoint dir (HDFS)', 'Metadata + state checkpoints for driver recovery and stateful ops (ssc.checkpoint(dir)).', 'store', 170, 36),
    ],
    groups=[G('win', 330, 62, 136, 134, 'window 10 s', 'window')],
    edges=[E('e1', 'src', 'recv'), E('essc', 'ssc', 'recv', 'data'),
           E('e2a', 'recv', 'b1'), E('e2b', 'recv', 'b2'), E('e2c', 'recv', 'b3'),
           E('e3a', 'b1', 'engine'), E('e3b', 'b2', 'engine'), E('e3c', 'b3', 'engine'),
           E('e4', 'engine', 'sink'), E('ec', 'engine', 'chk', 'data')],
    steps=[
        S('① Live records arrive continuously from Kafka, Flume or a socket.', on=['src'], flow=['e1']),
        S('② A receiver on an executor ingests them as replicated blocks; StreamingContext fixes the 5-second batch interval.', on=['recv', 'ssc'], flow=['essc']),
        S('③ After 5 s the JobScheduler cuts the received blocks into a batch → one RDD.', on=['b1'], flow=['e2a'], show=['b1']),
        S('④ The next interval gives the next RDD. This continuous sequence of RDDs is the DStream.', on=['b2'], flow=['e2b'], show=['b2']),
        S('⑤ DStream transformations run on every batch as ordinary Spark jobs.', on=['engine'], flow=['e3a', 'e3b']),
        S('⑥ Window op reduceByKeyAndWindow(10 s window, 5 s slide) combines the last two batches: 2 + 4 = 6 errors.', on=['b1', 'b2', 'engine'], show=['win']),
        S('⑦ Output operations push each batch result to HDFS, a database or a live dashboard.', on=['sink'], flow=['e4']),
        S('⑧ ssc.checkpoint(dir) saves metadata and state to HDFS while batch 10–15 s is processed.', on=['chk', 'b3'], flow=['e2c', 'e3c', 'ec'], show=['b3']),
        S('⑨ Failure! Lost batch RDDs are recomputed from lineage on the replicated input blocks…', on=['engine'], mark={'engine': 'lost'}),
        S('⑩ …and a restarted driver recovers from the checkpoint (StreamingContext.getOrCreate). With a write-ahead log, no received data is lost.', on=['engine', 'chk'], flow=['ec'], mark={'engine': 'run'}),
    ])

# ---------------------------------------------------------------- CI51 · ML Pipeline fit vs transform
SIMS['pipeline'] = dict(
    title='Spark ML Pipeline: fit() on training data vs transform() on new data', w=860, h=330,
    intro='Pick a chapter: fit() (training) or transform() (inference). T = Transformer, E = Estimator.',
    nodes=[
        N('trdf', 70, 95, 'Training DF\ntext · label', 'DataFrame with raw text and a numeric label (1.0 / 0.0).', 'data', 112),
        N('tok', 205, 95, 'Tokenizer (T)\n→ words', 'Transformer: transform() splits text into a words column. Learns nothing.', 'tr', 118),
        N('htf', 340, 95, 'HashingTF (T)\n→ features', 'Transformer: hashes words into a sparse term-frequency vector.', 'tr', 118),
        N('lr', 478, 95, 'LogisticRegression\n(E) .fit()', 'Estimator: fit() learns weights from features + label and returns a LogisticRegressionModel.', 'est', 136),
        N('pm', 635, 168, 'PipelineModel\n(a Transformer)', 'Returned by pipeline.fit(). Holds Tokenizer, HashingTF and the FITTED LR model.', 'model', 136, 60),
        N('tedf', 70, 245, 'Test DF\ntext only', 'New data: no label needed for prediction.', 'data', 112),
        N('tok2', 205, 245, 'Tokenizer (T)', 'Exactly the same Tokenizer settings.', 'tr', 118),
        N('htf2', 340, 245, 'HashingTF (T)', 'Exactly the same feature logic → no train/serve skew.', 'tr', 118),
        N('lrm', 478, 245, 'LR Model (T)\n.transform()', 'The fitted model is a Transformer: adds rawPrediction, probability and prediction.', 'model', 136),
        N('pred', 790, 245, 'Predictions\nprobability · prediction', 'Final DataFrame; .select("text", "prediction").show()', 'io', 128, 60),
    ],
    groups=[G('gfit', 12, 44, 548, 88, 'model = Pipeline(stages=[tok, htf, lr]).fit(training)', 'fit'),
            G('gtr', 12, 194, 548, 88, 'model.transform(test)', 'transform')],
    edges=[E('f1', 'trdf', 'tok'), E('f2', 'tok', 'htf'), E('f3', 'htf', 'lr'), E('f4', 'lr', 'pm'),
           E('t1', 'tedf', 'tok2'), E('t2', 'tok2', 'htf2'), E('t3', 'htf2', 'lrm'), E('t4', 'lrm', 'pred'),
           E('pml', 'pm', 'lrm', 'data')],
    jumps=[dict(label='fit() · training', at=0), dict(label='transform() · inference', at=5)],
    steps=[
        S('fit ①: training DataFrame — text plus numeric label (1 = complaint).', on=['trdf']),
        S('fit ②: Tokenizer is a Transformer → adds a words column.', on=['tok'], flow=['f1']),
        S('fit ③: HashingTF is a Transformer → adds a sparse features vector.', on=['htf'], flow=['f2']),
        S('fit ④: LogisticRegression is an Estimator → fit() learns weights from features + label.', on=['lr'], flow=['f3']),
        S('fit ⑤: pipeline.fit() returns a PipelineModel — every stage, with LR replaced by the fitted LR model.', on=['pm'], flow=['f4']),
        S('transform ①: new data has no label. Call model.transform(test) — NOT pipeline.transform.', on=['tedf', 'pm']),
        S('transform ②: the same Tokenizer…', on=['tok2'], flow=['t1']),
        S('transform ③: …the same HashingTF (identical feature logic)…', on=['htf2'], flow=['t2']),
        S('transform ④: …and the fitted LR model, now a Transformer, scores each vector.', on=['lrm'], flow=['t3', 'pml']),
        S('transform ⑤: output gains probability and prediction columns → show().', on=['pred'], flow=['t4']),
    ])

# ---------------------------------------------------------------- CI51 · Feature engineering
SIMS['features'] = dict(
    title='Feature engineering: extract → transform → select', w=860, h=330,
    intro='Follow one raw row (review = "late parcel", payment = UPI, amount = 420) into a feature vector.',
    nodes=[
        N('raw', 72, 165, 'Raw row\nreview · payment\namount', 'Models cannot use text or category strings directly.', 'data', 116, 84),
        N('tok', 235, 70, 'Tokenizer +\nHashingTF', 'Extraction: text → words → term frequencies.', 'tr', 124),
        N('idf', 385, 70, 'IDF (Estimator)\n→ tfidf', 'Learns inverse document frequency on TRAINING data; rare informative words get higher weight.', 'est', 124),
        N('sidx', 235, 165, 'StringIndexer (E)\nUPI → 1.0', 'Learns a category → index mapping (fit on training data).', 'est', 124),
        N('ohe', 385, 165, 'OneHotEncoder\n→ [0, 1, 0]', 'Turns the index into an indicator vector so no fake order is implied.', 'tr', 124),
        N('scal', 310, 262, 'StandardScaler\namount → z-score', 'Rescales numbers so large values do not dominate.', 'est', 140),
        N('va', 548, 165, 'VectorAssembler\n→ features', 'Concatenates all inputs into ONE numeric vector column (required by MLlib estimators).', 'tr', 130, 64),
        N('sel', 690, 165, 'Selector\nChiSq / Univariate', 'Keeps the top-k most informative existing dimensions (vs PCA, which creates new ones).', 'est', 124, 64),
        N('mdl', 806, 165, 'Classifier', 'Trains on compact, comparable features.', 'model', 84, 54),
    ],
    groups=[G('gx', 166, 22, 286, 86, 'EXTRACT', 'extract'), G('gt', 166, 118, 286, 180, 'TRANSFORM', 'transform'),
            G('gs', 622, 110, 136, 100, 'SELECT', 'select')],
    edges=[E('x1', 'raw', 'tok'), E('x2', 'tok', 'idf'), E('x3', 'idf', 'va'),
           E('t1', 'raw', 'sidx'), E('t2', 'sidx', 'ohe'), E('t3', 'ohe', 'va'),
           E('t4', 'raw', 'scal'), E('t5', 'scal', 'va'), E('s1', 'va', 'sel'), E('s2', 'sel', 'mdl')],
    steps=[
        S('① One raw row: review = "late parcel", payment = "UPI", amount = 420. Not usable by a model yet.', on=['raw']),
        S('② EXTRACT: text → words → term frequencies → TF-IDF weights.', on=['tok', 'idf'], flow=['x1', 'x2'], show=['gx']),
        S('③ TRANSFORM: "UPI" → index 1.0 → one-hot [0, 1, 0].', on=['sidx', 'ohe'], flow=['t1', 't2'], show=['gt']),
        S('④ TRANSFORM: amount 420 is standardized to a z-score.', on=['scal'], flow=['t4']),
        S('⑤ VectorAssembler joins everything into ONE numeric vector column: features.', on=['va'], flow=['x3', 't3', 't5']),
        S('⑥ SELECT: keep only the most informative dimensions (chi-square / univariate test vs label).', on=['sel'], flow=['s1'], show=['gs']),
        S('⑦ The classifier trains on compact, comparable features → better accuracy and faster training.', on=['mdl'], flow=['s2']),
    ])

# ---------------------------------------------------------------- CI51 · CrossValidator
SIMS['cv'] = dict(
    title='Model selection with CrossValidator', w=800, h=330,
    intro='Tune regParam with 3-fold cross-validation without ever touching the test set.',
    nodes=[
        N('data', 66, 170, 'Labelled data\n(student rows)', 'All rows with the known final score (label).', 'data', 108, 64),
        N('train', 210, 110, 'Training 80 %', 'Used for fitting AND for cross-validation folds.', 'data', 112, 46),
        N('test', 210, 268, 'Test 20 %\n(untouched)', 'Locked away until the very end.', 'store', 112, 50),
        N('grid', 395, 40, 'ParamGridBuilder\nregParam ∈ {0.01, 0.1}', 'Lists the hyper-parameter settings to try.', 'est', 190, 46),
        N('f1', 395, 118, 'Fold 1: fit 2/3 · validate 1/3', 'Each fold is held out once.', 'rdd', 200, 36),
        N('f2', 395, 170, 'Fold 2: fit 2/3 · validate 1/3', 'Each fold is held out once.', 'rdd', 200, 36),
        N('f3', 395, 222, 'Fold 3: fit 2/3 · validate 1/3', 'Each fold is held out once.', 'rdd', 200, 36),
        N('ev', 585, 170, 'Evaluator\navg RMSE per setting', 'RegressionEvaluator(metricName="rmse"): 0.01 → 4.1, 0.1 → 3.6.', 'plan', 140, 60),
        N('best', 730, 100, 'Best: regParam 0.1\nrefit on all training', 'cvModel.bestModel is refit on the full training set.', 'model', 128, 56),
        N('final', 730, 268, 'Test RMSE\nreport once', 'The honest estimate of performance on unseen students.', 'io', 128, 56),
    ],
    edges=[E('d1', 'data', 'train'), E('d2', 'data', 'test'), E('g1', 'grid', 'f1'),
           E('r1', 'train', 'f1'), E('r2', 'train', 'f2'), E('r3', 'train', 'f3'),
           E('v1', 'f1', 'ev'), E('v2', 'f2', 'ev'), E('v3', 'f3', 'ev'),
           E('b1', 'ev', 'best'), E('b2', 'best', 'final'), E('t1', 'test', 'final', 'data')],
    steps=[
        S('① Split once: 80 % training, 20 % test. The test set is locked away.', on=['data', 'train', 'test'], flow=['d1', 'd2']),
        S('② ParamGridBuilder lists the settings: regParam ∈ {0.01, 0.1}.', on=['grid']),
        S('③ CrossValidator(numFolds = 3): each setting is fit on 2 folds and validated on the 3rd → 2 × 3 = 6 fits.', on=['f1', 'f2', 'f3'], flow=['r1', 'r2', 'r3', 'g1']),
        S('④ The evaluator averages RMSE per setting: 0.01 → 4.1, 0.1 → 3.6 (lower is better).', on=['ev'], flow=['v1', 'v2', 'v3']),
        S('⑤ The best setting is refit on the FULL training set → cvModel.bestModel.', on=['best'], flow=['b1']),
        S('⑥ Only now is the untouched test set scored — report this RMSE once.', on=['final', 'test'], flow=['b2', 't1']),
    ])

# ------------------------------------------------------------------------- geometry + render
def _border(n, tx, ty):
    cx, cy, w, h = n['x'], n['y'], n['w'] / 2, n['h'] / 2
    dx, dy = tx - cx, ty - cy
    if dx == 0 and dy == 0:
        return cx, cy
    sx = w / abs(dx) if dx else math.inf
    sy = h / abs(dy) if dy else math.inf
    s = min(sx, sy)
    return cx + dx * s, cy + dy * s

def _path(sim, e):
    nodes = {n['id']: n for n in sim['nodes']}
    a, b = nodes[e['a']], nodes[e['b']]
    pts = [tuple(p) for p in e['via']]
    first = pts[0] if pts else (b['x'], b['y'])
    last = pts[-1] if pts else (a['x'], a['y'])
    x0, y0 = _border(a, *first)
    x1, y1 = _border(b, *last)
    px, py = last
    d = math.hypot(x1 - px, y1 - py) or 1
    x1, y1 = x1 - (x1 - px) / d * 3, y1 - (y1 - py) / d * 3
    seq = [(x0, y0)] + pts + [(x1, y1)]
    return 'M ' + ' L '.join(f'{x:.1f} {y:.1f}' for x, y in seq), seq

def _wrap_label(label):
    return label.split('\n')

def render_svg(key, sim, uid):
    w, h = sim['w'], sim['h']
    out = [f'<svg class="sim-svg" viewBox="0 0 {w} {h}" role="img" aria-labelledby="{uid}-t">'
           f'<title id="{uid}-t">{esc(sim["title"])}</title>'
           f'<defs><marker id="{uid}-tip" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
           '<path d="M0 0 10 5 0 10z" fill="currentColor"/></marker></defs>']
    for t in sim.get('texts', []):
        out.append(f'<text class="sim-code" x="{t["x"]}" y="{t["y"]}">{esc(t["t"])}</text>')
    for g in sim.get('groups', []):
        out.append(f'<g class="sg {g["cls"]}" data-id="{g["id"]}"><rect x="{g["x"]}" y="{g["y"]}" width="{g["w"]}" height="{g["h"]}" rx="12"/>'
                   f'<text x="{g["x"] + 10}" y="{g["y"] + 14}">{esc(g["label"])}</text></g>')
    for dco in sim.get('deco', []):
        out.append(f'<g class="sdeco" data-id="{dco["id"]}"><line x1="{dco["x1"]}" y1="{dco["y1"]}" x2="{dco["x2"]}" y2="{dco["y2"]}"/>'
                   f'<text x="{dco["x1"]}" y="{dco["y2"] + 14}">{esc(dco["label"])}</text></g>')
    for e in sim['edges']:
        d, seq = _path(sim, e)
        lab = ''
        if e['label']:
            segs = list(zip(seq, seq[1:]))
            (ax, ay), (bx, by) = max(segs, key=lambda q: math.hypot(q[1][0] - q[0][0], q[1][1] - q[0][1]))
            lab = f'<text class="elabel" x="{(ax + bx) / 2:.1f}" y="{(ay + by) / 2 - 6:.1f}">{esc(e["label"])}</text>'
        out.append(f'<g class="se {e["cls"]}" data-id="{e["id"]}"><path d="{d}" marker-end="url(#{uid}-tip)"/>{lab}</g>')
    for n in sim['nodes']:
        lines = _wrap_label(n['label'])
        x, y, nw, nh = n['x'], n['y'], n['w'], n['h']
        rows = []
        for i, line in enumerate(lines):
            dy = 14 * (i - (len(lines) - 1) / 2)
            rows.append(f'<text class="{"nt" if i == 0 else "ns"}" x="{x}" y="{y + dy:.1f}">{esc(line)}</text>')
        aria = esc(n['label'].replace('\n', ' — '), quote=True)
        out.append(f'<g class="sn {n["kind"]}" data-id="{n["id"]}" tabindex="0" role="button" aria-label="{aria}: show role">'
                   f'<rect x="{x - nw / 2:.1f}" y="{y - nh / 2:.1f}" width="{nw}" height="{nh}" rx="10"/>{"".join(rows)}</g>')
    out.append('</svg>')
    return ''.join(out)

def render_sim(key, code):
    sim = SIMS[key]
    uid = f'sim-{code.lower()}-{key}'
    roles = {n['id']: [n['label'].split('\n')[0], n['role']] for n in sim['nodes']}
    data = dict(steps=sim['steps'], jumps=sim.get('jumps', []), roles=roles, intro=sim['intro'])
    jumps = ''.join(f'<button type="button" class="sim-jump" data-at="{j["at"]}" data-play="{int(j.get("play", False))}">{esc(j["label"])}</button>'
                    for j in sim.get('jumps', []))
    steps = ''.join(f'<li>{esc(s["c"])}</li>' for s in sim['steps'])
    payload = json.dumps(data, ensure_ascii=False).replace('</', '<' + chr(92) + '/')
    return (f'<figure class="sim" id="{uid}" data-sim="{key}">'
            f'<figcaption class="sim-head"><span class="sim-kicker">INTERACTIVE SIMULATOR</span><strong>{esc(sim["title"])}</strong></figcaption>'
            f'<div class="sim-controls js-only">{jumps}<span class="sim-spacer"></span>'
            '<button type="button" class="sim-btn" data-act="play" aria-label="Play">▶ Play</button>'
            '<button type="button" class="sim-btn" data-act="step" aria-label="Next step">Step →</button>'
            '<button type="button" class="sim-btn" data-act="reset" aria-label="Reset">↺ Reset</button>'
            '<span class="sim-count" aria-hidden="true"></span></div>'
            f'<div class="sim-stage">{render_svg(key, sim, uid)}<div class="sim-pop" role="status" hidden></div></div>'
            f'<p class="sim-cap js-only" aria-live="polite">{esc(sim["intro"])}</p>'
            f'<ol class="sim-steps">{steps}</ol>'
            f'<script type="application/json" class="sim-data">{payload}</script>'
            '</figure>')

# ---------------------------------------------------------------- Structured Streaming table sim
_TRIGGERS = [
    (['cat dog', 'dog'], [('cat', 1), ('dog', 2)], {'cat', 'dog'}),
    (['owl cat'], [('cat', 2), ('dog', 2), ('owl', 1)], {'cat', 'owl'}),
    (['dog owl'], [('cat', 2), ('dog', 3), ('owl', 2)], {'dog', 'owl'}),
]

def render_stream_sim(code):
    uid = f'sim-{code.lower()}-structured'
    cols = []
    for t, (inp, result, changed) in enumerate(_TRIGGERS, 1):
        rows_in = ''.join(f'<li>“{esc(r)}”</li>' for r in inp)
        res = ''.join(f'<tr class="{"chg" if w in changed else ""}"><td>{w}</td><td>{c}</td></tr>' for w, c in result)
        upd = ''.join(f'<tr><td>{w}</td><td>{c}</td></tr>' for w, c in result if w in changed)
        comp = ''.join(f'<tr><td>{w}</td><td>{c}</td></tr>' for w, c in result)
        cols.append(
            f'<div class="trig" data-t="{t}"><h6>Trigger T{t} · +{len(inp)} new row{"s" if len(inp) > 1 else ""}</h6>'
            f'<ul class="in-rows">{rows_in}</ul>'
            f'<p class="lbl">Result table (running counts)</p><table class="mini"><tr><th>word</th><th>count</th></tr>{res}</table>'
            f'<p class="lbl">Written to sink</p>'
            f'<div class="out" data-mode="complete"><span class="mtag">COMPLETE</span><table class="mini">{comp}</table></div>'
            f'<div class="out" data-mode="update"><span class="mtag">UPDATE</span><table class="mini">{upd}</table></div>'
            f'<div class="out bad" data-mode="append"><span class="mtag">APPEND</span><p>✗ AnalysisException — streaming aggregation without a watermark has no final rows to append.</p></div></div>')
    return (f'<figure class="sim stream-sim" id="{uid}" data-sim="structured" data-mode="update">'
            '<figcaption class="sim-head"><span class="sim-kicker">INTERACTIVE SIMULATOR</span><strong>Unbounded input table → result table → output mode</strong></figcaption>'
            '<div class="sim-controls js-only"><span class="mode-label">Output mode:</span>'
            '<button type="button" class="sim-jump mode" data-mode="append">Append</button>'
            '<button type="button" class="sim-jump mode" data-mode="update" aria-pressed="true">Update</button>'
            '<button type="button" class="sim-jump mode" data-mode="complete">Complete</button><span class="sim-spacer"></span>'
            '<button type="button" class="sim-btn" data-act="play">▶ Play</button><button type="button" class="sim-btn" data-act="step">Step →</button>'
            '<button type="button" class="sim-btn" data-act="reset">↺ Reset</button><span class="sim-count"></span></div>'
            '<p class="stream-query"><code>words.groupBy("word").count().writeStream.outputMode(<b class="qm">"update"</b>).format("console").start()</code></p>'
            f'<div class="trig-grid">{"".join(cols)}</div>'
            '<p class="sim-cap js-only" aria-live="polite">Pick a mode, then press Step → to fire triggers. Highlighted rows changed in that trigger.</p>'
            '<p class="sim-note">Append works for this query only with an event-time window + <code>withWatermark()</code>; then each window is written once, after the watermark passes it.</p>'
            '</figure>')

def sim_html(key, code):
    if key == 'structured':
        return render_stream_sim(code)
    return render_sim(key, code)
