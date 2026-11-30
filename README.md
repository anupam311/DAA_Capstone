# [Mini-Courier Planner](https://mini-courier-planner.streamlit.app)

## Introduction

Mini-Courier Planner is a Python-based project that helps plan parcel deliveries. It uses sorting, the 0/1 Knapsack algorithm, Dijkstra's algorithm, and the Nearest Neighbour approach to calculate an efficient delivery plan.

The project supports JSON, CSV, and Excel input files. It also provides a web interface built using Streamlit.

## Live Demo
https://mini-courier-planner.streamlit.app

## Features

- Load parcel and location data from JSON, CSV, and XLSX files.
- Sort parcels using Merge Sort and Quick Sort.
- Select parcels using the 0/1 Knapsack algorithm.
- Find shortest paths using Dijkstra's algorithm.
- Generate a delivery route using the Nearest Neighbour algorithm.
- Compare algorithm performance using graphs.
- Use the project through either a command-line interface or a web interface.

## Technologies Used

- Python
- Streamlit
- NumPy (if used in the implementation)
- Matplotlib
- OpenPyXL
- JSON, CSV, and Excel

## Project Structure

```text
Mini-Courier-Planner/
│
├── main.py
├── parcel.py
├── data_converter.py
├── sorting.py
├── knapsack.py
├── graph.py
├── dijkstra.py
├── tsp.py
├── performance.py
│
├── data/
│   ├── input/
│   ├── processed/
│   ├── parcels.json
│   └── locations.json
│
├── results/
├── screenshots/
├── report/
├── tests/
│
├── requirements.txt
├── README.md
└── .gitignore
```

## Installation

Clone the repository:

```bash
git clone <YOUR-GITHUB-REPOSITORY-URL>
cd Mini-Courier-Planner
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Run the Command-Line Application

```bash
python main.py
```

## Run the Web Application

```bash
python -m streamlit run app.py
```

The application will open in your browser.

## Algorithms Used

1. Merge Sort – Sorts parcels according to priority, value, and ID.
2. Quick Sort – Provides another sorting implementation for comparison.
3. 0/1 Knapsack – Selects parcels within the vehicle's weight capacity.
4. Dijkstra's Algorithm – Calculates shortest paths between locations.
5. Nearest Neighbour – Generates a delivery route.

## Performance Analysis

The project includes performance testing for sorting, Knapsack, Dijkstra's algorithm, and TSP route construction. The generated graphs and CSV results are stored in the `results/` directory.

## Conclusion

Mini-Courier Planner demonstrates the use of fundamental Data Structures and Algorithms in a practical parcel delivery planning problem. It provides both command-line and web-based access to the implemented algorithms.