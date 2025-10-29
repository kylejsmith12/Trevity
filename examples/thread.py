import threading
import time

def fetch_data(name):
    print(f"Starting {name}")
    time.sleep(2)
    print(f"Done {name}")

def fibonacci(n):
    """Generate the first n Fibonacci numbers and their total sum."""
    seq = [0, 1]
    for _ in range(2, n):
        seq.append(seq[-1] + seq[-2])
    seq = seq[:n]
    return seq, sum(seq)

n = 1000

t1 = threading.Thread(target=fetch_data, args=("Task1",))
t2 = threading.Thread(target=fetch_data, args=("Task2",))

t1.start()
t2.start()

print("test")

fib_seq, fib_sum = fibonacci(n)
print(f"Generated {n} Fibonacci numbers.")
print("First 10 Fibonacci numbers:", fib_seq[:10])
print("Sum of all Fibonacci numbers:", fib_sum)
print("Finished computing Fibonacci while threads were working!")

t1.join()
t2.join()

print("All threads done.")
