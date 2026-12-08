"""The committed offset is the NEXT record the group will read."""
from confluent_kafka import ConsumerGroupTopicPartitions, TopicPartition
from confluent_kafka.admin import AdminClient, OffsetSpec
from .kafka_producer import CATEGORIES, TOPICS, settings
from .redis_client import cached

def measure():
    admin=AdminClient(settings())
<<<<<<< HEAD
=======
<<<<<<< HEAD
=======
<<<<<<< HEAD
>>>>>>> e13c3925dcd96f3466ebe390655b7a534a2e5ff9
>>>>>>> 2877c2b069f69e199640337af890b06886d78ec0
    metadata = admin.list_topics(timeout=2).topics
    available = {
        topic: sorted(metadata[topic].partitions)
        for topic in TOPICS if topic in metadata and not metadata[topic].error
    }
    partitions = [TopicPartition(topic, p) for topic, ids in available.items() for p in ids]
    if not partitions:
        return {"partitions": available, "lag": {}}
<<<<<<< HEAD
=======
<<<<<<< HEAD
=======
=======
    partitions=[TopicPartition(topic,p) for topic in TOPICS for p in range(3)]
>>>>>>> 29e7754b5dfa2f15969c26ba702eeda16855e852
>>>>>>> e13c3925dcd96f3466ebe390655b7a534a2e5ff9
>>>>>>> 2877c2b069f69e199640337af890b06886d78ec0
    ends=admin.list_offsets({tp:OffsetSpec.latest() for tp in partitions},request_timeout=2)
    groups={c+"-processing-group":[tp for tp in partitions if tp.topic=="orders."+c] for c in CATEGORIES}
    groups["analytics-group"]=partitions
    commits={g:admin.list_consumer_group_offsets([ConsumerGroupTopicPartitions(g,tps)],request_timeout=2)[g]
<<<<<<< HEAD
             for g,tps in groups.items() if tps}
=======
<<<<<<< HEAD
             for g,tps in groups.items() if tps}
=======
<<<<<<< HEAD
             for g,tps in groups.items() if tps}
=======
             for g,tps in groups.items()}
>>>>>>> 29e7754b5dfa2f15969c26ba702eeda16855e852
>>>>>>> e13c3925dcd96f3466ebe390655b7a534a2e5ff9
>>>>>>> 2877c2b069f69e199640337af890b06886d78ec0
    lag={}
    for group,future in commits.items():
        try:
            offsets=future.result().topic_partitions
            for tp in offsets:
                if tp.offset>=0 and not tp.error:
                    lag[f"{group}/{tp.topic}/{tp.partition}"]=max(0,ends[tp].result().offset-tp.offset)
        except Exception:
            continue
<<<<<<< HEAD
=======
<<<<<<< HEAD
=======
<<<<<<< HEAD
>>>>>>> e13c3925dcd96f3466ebe390655b7a534a2e5ff9
>>>>>>> 2877c2b069f69e199640337af890b06886d78ec0
    return {"partitions": available, "lag": lag}

def snapshot():
    try:
        return cached("broker-partitions-and-lag",10,measure)[0]
    except Exception:
        return {"partitions": {}, "lag": {}}
<<<<<<< HEAD
=======
<<<<<<< HEAD
=======
=======
    return lag

def snapshot():
    try:
        return cached("lag",10,measure)[0]
    except Exception:
        return {}
>>>>>>> 29e7754b5dfa2f15969c26ba702eeda16855e852
>>>>>>> e13c3925dcd96f3466ebe390655b7a534a2e5ff9
>>>>>>> 2877c2b069f69e199640337af890b06886d78ec0

