# Mini-Courier Planner

A Python-based courier planning system developed as part of the Design and Analysis of Algorithms (DAA) capstone assignment.

The system prioritizes parcels, selects the most valuable combination within the courier's weight capacity, and calculates efficient delivery routes using graph algorithms.

## Features

- Parcel prioritization using Merge Sort and Quick Sort.
- Optimal parcel selection using 0/1 Knapsack Dynamic Programming.
- Shortest-path calculation using Dijkstra's Algorithm.
- Delivery route planning using the Nearest Neighbor TSP heuristic.
- Performance measurement and comparison of algorithms.
- Support for JSON, CSV, and Excel (.xlsx) input files.
- Automatic conversion of input data into a standardized JSON format.

## Technologies Used

- Python
- JSON and CSV
- OpenPyXL
- Matplotlib
- Python unittest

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
git clone https://github.com/anupam311/Mini-Courier-Planner.git
cd Mini-Courier-Planner
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## Running the Application

Run using the default JSON datasets:

```bash
python main.py
```

### Using CSV Files

```bash
python main.py --parcels data/input/parcels.csv --locations data/input/roads.csv --capacity 15 --hub HUB
```

### Using Excel Files

```bash
python main.py --parcels data/input/parcels.xlsx --locations data/input/roads.xlsx --capacity 15 --hub HUB
```

The application converts the supplied input files into standardized JSON files in `data/processed/` before executing the planning algorithms.

## Input Data Format

### Parcel Data

Required fields:

| Field | Description |
|---|---|
| id | Unique