def sortAndFindMedian(numbers):
    # Sort numbers using Bubble Sort and return the median value.
    n = len(numbers)
    
    # Bubble Sort algorithm
    for i in range(n):
        for j in range(0, n - i - 1):
            if numbers[j] > numbers[j + 1]:
                numbers[j], numbers[j + 1] = numbers[j + 1], numbers[j]
    
    # Find Median by looking at the middle element 
    if n == 0:
        return None
    
    if n % 2 == 0:
        return (numbers[n // 2 - 1] + numbers[n // 2]) / 2
    else:
        return numbers[n // 2]

# Command line interface to test the function
def main():
    print("--- Median Finder ---")
    user_input = input("Enter numbers separated by spaces (e.g. 3 1 4 2 5): ").strip()

    if not user_input:
        print("No input provided.")
        return

    try:
        numbers = [float(x) for x in user_input.split()]
        median = sortAndFindMedian(numbers)
        print(f"\nSorted list: {numbers}")
        print(f"Median: {median}")
    except ValueError:
        print("Please enter only numeric values.")


if __name__ == "__main__":
    main()