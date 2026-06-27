from graph import graph

def main():
    result = graph.invoke(
        {
            "destination": "Japan"
        }
    )

    print(result["itinerary"])


if __name__ == "__main__":
    main()
