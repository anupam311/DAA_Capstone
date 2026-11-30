
import tempfile
from pathlib import Path

import streamlit as st

from data_converter import convert_parcel_file, convert_location_file
from parcel import load_parcels, load_locations
from sorting import merge_sort_parcels, quick_sort_parcels
from knapsack import zero_one_knapsack
from graph import build_graph
from dijkstra import shortest_path
from tsp import build_distance_matrix, nearest_neighbor_tsp


BASE_DIR = Path(__file__).resolve().parent
DEFAULT_PARCELS = BASE_DIR / "data" / "parcels.json"
DEFAULT_LOCATIONS = BASE_DIR / "data" / "locations.json"
RESULTS_DIR = BASE_DIR / "results"


st.set_page_config(
    page_title="Mini-Courier Planner",
    page_icon="📦",
    layout="wide"
)

st.title("📦 Mini-Courier Planner")
st.write("Parcel selection and delivery route planning using algorithms.")

st.divider()

st.header("1. Input Data")

input_mode = st.radio(
    "Choose input method:",
    ["Use Sample Data", "Upload Your Own Files"],
    horizontal=True
)

parcel_file = DEFAULT_PARCELS
location_file = DEFAULT_LOCATIONS

capacity_override = None
hub_override = None

if input_mode == "Upload Your Own Files":
    col1, col2 = st.columns(2)

    with col1:
        parcel_upload = st.file_uploader(
            "Upload Parcel Data",
            type=["json", "csv", "xlsx"]
        )

    with col2:
        location_upload = st.file_uploader(
            "Upload Road Data",
            type=["json", "csv", "xlsx"]
        )

    capacity_override = st.number_input(
        "Vehicle capacity (used for CSV/Excel or as an override)",
        min_value=0,
        value=15,
        step=1
    )

    hub_override = st.text_input(
        "Starting hub (used for CSV/Excel or as an override)",
        value="HUB"
    ).strip()

    if parcel_upload is None or location_upload is None:
        st.info("Upload both files to continue.")
        st.stop()

    if not hub_override:
        st.error("Please enter a starting hub.")
        st.stop()


if st.button("Run Mini-Courier Planner", type="primary"):
    try:
        with st.spinner("Processing data and running algorithms..."):

            with tempfile.TemporaryDirectory() as temp_folder:
                temp_folder = Path(temp_folder)

                if input_mode == "Upload Your Own Files":
                    parcel_file = temp_folder / Path(parcel_upload.name).name
                    location_file = temp_folder / Path(location_upload.name).name

                    parcel_file.write_bytes(parcel_upload.getvalue())
                    location_file.write_bytes(location_upload.getvalue())

                processed_parcels = temp_folder / "parcels.json"
                processed_locations = temp_folder / "locations.json"

                converted_parcels = convert_parcel_file(
                    parcel_file,
                    processed_parcels,
                    capacity_override
                )

                converted_locations = convert_location_file(
                    location_file,
                    processed_locations,
                    hub_override
                )

                parcels, capacity = load_parcels(converted_parcels)

                hub, locations, roads = load_locations(converted_locations)

                for parcel in parcels:
                    if parcel["destination"] not in locations:
                        raise ValueError(
                            f"Unknown destination for parcel {parcel['id']}: "
                            f"{parcel['destination']}"
                        )

                merge_result, merge_count = merge_sort_parcels(parcels)
                quick_result, quick_count = quick_sort_parcels(parcels)

                knapsack_result = zero_one_knapsack(
                    merge_result,
                    capacity
                )

                selected = knapsack_result["selected_parcels"]

                graph = build_graph(locations, roads)

                destinations = sorted(
                    {p["destination"] for p in selected},
                    key=str
                )

                shortest_paths = []

                for destination in destinations:
                    result = shortest_path(graph, hub, destination)
                    shortest_paths.append(result)

                route_locations = [hub] + [
                    destination
                    for destination in destinations
                    if destination != hub
                ]

                tsp_result = None

                if len(route_locations) > 1:
                    distance_matrix = build_distance_matrix(
                        graph,
                        route_locations
                    )

                    tsp_result = nearest_neighbor_tsp(
                        distance_matrix,
                        hub
                    )

                # Save results for displaying after temporary files close.
                result_data = {
                    "parcels": parcels,
                    "merge_result": merge_result,
                    "quick_result": quick_result,
                    "merge_count": merge_count,
                    "quick_count": quick_count,
                    "knapsack": knapsack_result,
                    "selected": selected,
                    "hub": hub,
                    "capacity": capacity,
                    "shortest_paths": shortest_paths,
                    "tsp": tsp_result
                }

        st.session_state["planner_results"] = result_data
        st.success("Planning completed successfully!")

    except Exception as error:
        st.error(f"Unable to process the data: {error}")


# Display results
if "planner_results" in st.session_state:
    data = st.session_state["planner_results"]

    st.divider()
    st.header("2. Parcel Sorting")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Merge Sort")
        st.metric("Comparisons", data["merge_count"])
        st.dataframe(data["merge_result"], use_container_width=True)

    with col2:
        st.subheader("Quick Sort")
        st.metric("Comparisons", data["quick_count"])
        st.dataframe(data["quick_result"], use_container_width=True)

    st.divider()
    st.header("3. Parcel Selection - 0/1 Knapsack")

    knapsack = data["knapsack"]

    col1, col2, col3 = st.columns(3)

    col1.metric("Selected Weight", knapsack["total_weight"])
    col2.metric("Total Parcel Value", knapsack["total_value"])
    col3.metric("Unused Capacity", knapsack["unused_capacity"])

    st.subheader("Selected Parcels")

    if data["selected"]:
        st.dataframe(data["selected"], use_container_width=True)
    else:
        st.info("No parcels were selected.")

    st.divider()
    st.header("4. Delivery Route Planning")

    st.write(f"**Starting Hub:** {data['hub']}")

    st.subheader("Shortest Paths from Hub")

    if data["shortest_paths"]:
        for result in data["shortest_paths"]:
            if result["path"]:
                st.write(
                    f"**{result['destination']}**: "
                    f"{' → '.join(result['path'])} "
                    f"(Distance: {result['distance']})"
                )
            else:
                st.warning(
                    f"No route available to {result['destination']}."
                )
    else:
        st.info("No delivery destinations were selected.")

    st.subheader("Nearest Neighbor Delivery Route")

    if data["tsp"]:
        st.success(
            " → ".join(data["tsp"]["route"])
        )
        st.metric(
            "Total Route Distance",
            data["tsp"]["total_distance"]
        )
    else:
        st.info("No delivery route is required.")

    st.divider()
    st.header("5. Performance Analysis")

    st.write(
        "The following graphs show the algorithm performance "
        "measured during the project's benchmark tests."
    )

    charts = [
        ("sorting_comparison.png", "Sorting Algorithm Comparison"),
        ("knapsack_performance.png", "Knapsack Performance"),
        ("dijkstra_performance.png", "Dijkstra Performance"),
        ("tsp_performance.png", "Nearest Neighbor TSP Performance")
    ]

    for filename, title in charts:
        chart_path = RESULTS_DIR / filename

        if chart_path.exists():
            st.subheader(title)
            st.image(str(chart_path), use_container_width=True)
        else:
            st.info(f"Chart not found: {filename}")

    csv_path = RESULTS_DIR / "performance_results.csv"

    if csv_path.exists():
        with open(csv_path, "rb") as file:
            st.download_button(
                "Download Performance Results (CSV)",
                data=file,
                file_name="performance_results.csv",
                mime="text/csv"
            )

    st.divider()
    st.header("6. Final Summary")

    st.write(f"**Total Parcels:** {len(data['parcels'])}")
    st.write(f"**Selected Parcels:** {len(data['selected'])}")
    st.write(f"**Vehicle Capacity:** {data['capacity']}")
    st.write(f"**Weight Used:** {knapsack['total_weight']}")
    st.write(f"**Total Value:** {knapsack['total_value']}")

    if data["tsp"]:
        st.write(
            f"**Delivery Route:** {' → '.join(data['tsp']['route'])}"
        )
        st.write(
            f"**Total Distance:** {data['tsp']['total_distance']}"
        )

    st.success("Mini-Courier Planner finished successfully!")
