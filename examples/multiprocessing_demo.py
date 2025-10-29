from multiprocessing import Process
import time

def heavy_compute(x):
    print(f"Computing {x}")
    time.sleep(2)
    print(f"Done {x}")

if __name__ == "__main__":
    p1 = Process(target=heavy_compute, args=(1,))
    p2 = Process(target=heavy_compute, args=(2,))

    p1.start()
    p2.start()

    p1.join()
    p2.join()

    print("All done!")
