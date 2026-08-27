from src.ranker import rank_candidates, print_ranking, print_top_candidates


def main():
    results = rank_candidates()

    print_ranking(results)

    print_top_candidates(
        results,
        top_n=5,
    )


if __name__ == "__main__":
    main()
