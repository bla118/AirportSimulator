import simpy
import random
import pandas as pd

RANDOM_SEED = 42
LAMDA = 50
MEAN_SERVICE_TIME = 0.75
TOTAL_WAIT_TIME = 0
NUM_PASSENGERS_THROUGH = 0

def source(env, name, ID_CHECK, PERSONAL_CHECK):
    wait = 0
    arrive = env.now
    #print(f'{arrive:.2f} {name}: Arrived')
    # passenger waits for available ID checker
    with ID_CHECK.request() as req:
        yield req
        wait += env.now - arrive
        #print(f'{name} waited {wait:.2f} for ID CHECK')
        service_time = random.expovariate(1 / MEAN_SERVICE_TIME)
        yield env.timeout(service_time)
        #print(f'{env.now:.2f} {name}: Finished ID check ')
    
    # finds the shortest line of the personal-check queues
    shortest_personal_checker = min(PERSONAL_CHECK, key=lambda r:len(r.queue))
    after_id_time = env.now
    #print(f'{name} picks {shortest_personal_checker}')
    with shortest_personal_checker.request() as req:
        global TOTAL_WAIT_TIME
        global NUM_PASSENGERS_THROUGH
        yield req
        wait += env.now - after_id_time
        TOTAL_WAIT_TIME += wait
        NUM_PASSENGERS_THROUGH += 1
        #print(f'{name} waited {wait:.2f} for PERSONAL CHECK')
        service_time = random.uniform(0.5, 1)
        yield env.timeout(service_time)
        #print(f'{env.now:.2f} {name}: Finished personal check ')



def passengers(env, ID_CHECK, PERSONAL_CHECK):
    person_i = 0
    while True:
        person_i += 1
        env.process(source(env, f"Passenger {person_i}", ID_CHECK, PERSONAL_CHECK))
        interarrival = random.expovariate(LAMDA)
        yield env.timeout(interarrival)

def sim(NUM_ID_CHECKERS, NUM_PERSONAL_CHECKERS):
    global TOTAL_WAIT_TIME
    global NUM_PASSENGERS_THROUGH
    TOTAL_WAIT_TIME = 0
    NUM_PASSENGERS_THROUGH = 0

    env = simpy.Environment()
    ID_CHECK = simpy.Resource(env, capacity = NUM_ID_CHECKERS)
    PERSONAL_CHECK = [simpy.Resource(env, capacity = 1) for _ in range(NUM_PERSONAL_CHECKERS)]
    env.process(passengers(env, ID_CHECK, PERSONAL_CHECK))
    env.run(until=120)

    print(f'Total waiting time through security for the {NUM_PASSENGERS_THROUGH} passengers: {TOTAL_WAIT_TIME:.2f}')
    print(f'Average waiting time through security for the {NUM_PASSENGERS_THROUGH} passengers: {(TOTAL_WAIT_TIME/NUM_PASSENGERS_THROUGH):.2f}')
    res.append({
        "ID Checkers": NUM_ID_CHECKERS,
        "Personal Checkers": NUM_PERSONAL_CHECKERS,
        "Average Waiting Time": TOTAL_WAIT_TIME/NUM_PASSENGERS_THROUGH
    })

res = []


for i in range(28, 33):
    for j in range(28, 33):
        random.seed(RANDOM_SEED)
        sim(i, j)

df = pd.DataFrame(res)
print(df[df["Average Waiting Time"] < 15])