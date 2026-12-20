from collections import defaultdict
from urllib.parse import quote, urlencode


# ======================================
# DISCOVERY CONFIGURATION
# ======================================

MINIMUM_COMMITS = 3

# Optional exceptions for meaningful projects
# missed by automatic discovery.

EXTRA_PUBLIC_REPOSITORIES = set()

# Optional exclusions for projects that
# should not appear in the portfolio.

EXCLUDED_REPOSITORIES = set()


# ======================================
# PUBLIC COLLABORATION DISCOVERY
# ======================================

def discover_collaborations(api, owner):

    commits = defaultdict(set)
    names = {}

    print("\nDiscovering collaborative repositories...")

    for page in range(1, 11):

        query = urlencode({
            "q": (
                f"author:{owner} "
                "is:public merge:false"
            ),
            "per_page": 100,
            "page": page,
        })

        result = api(
            f"/search/commits?{query}",
            anonymous=True,
        )

        if not isinstance(result, dict):

            raise RuntimeError(
                "Unexpected collaboration search response."
            )

        if result.get("incomplete_results"):

            raise RuntimeError(
                "GitHub returned incomplete results. "
                "Existing project artwork has been preserved."
            )

        if result.get("total_count", 0) > 1000:

            raise RuntimeError(
                "Contribution history exceeds the search "
                "limit. A narrower search is required."
            )

        items = result.get("items", [])

        for item in items:

            repo = item.get("repository") or {}
            author = item.get("author") or {}

            repo_owner = (
                repo.get("owner") or {}
            ).get("login", "")

            full_name = repo.get("full_name", "")
            sha = item.get("sha")

            # Require verified authorship.

            if (
                author.get("login", "").casefold()
                != owner.casefold()
            ):

                continue

            # Exclude repositories that we own.

            if repo_owner.casefold() == owner.casefold():

                continue

            # Never include private repositories.

            if repo.get("private") is not False:

                continue

            if not full_name or not sha:

                continue

            key = full_name.casefold()

            names[key] = full_name
            commits[key].add(sha)

        if len(items) < 100:

            break

    # ======================================
    # SELECT QUALIFYING PROJECTS
    # ======================================

    candidates = {
        key: names[key]

        for key, history in commits.items()

        if len(history) >= MINIMUM_COMMITS
    }

    # Allow a meaningful collaboration that
    # does not meet the automatic threshold.

    for name in EXTRA_PUBLIC_REPOSITORIES:

        candidates[name.casefold()] = name

    excluded = {
        name.casefold()
        for name in EXCLUDED_REPOSITORIES
    }

    selected = []
    seen_ids = set()

    for key, name in candidates.items():

        if key in excluded:

            continue

        parts = name.split("/")

        if len(parts) != 2:

            raise ValueError(
                f"Invalid repository name: {name}"
            )

        repo_owner, repo_name = parts

        if repo_owner.casefold() == owner.casefold():

            continue

        # Retrieve complete repository metadata,
        # including language, topics and visibility.

        repo = api(
            f"/repos/{quote(repo_owner, safe='')}/"
            f"{quote(repo_name, safe='')}",
            anonymous=True,
        )

        if (
            repo.get("private") is not False

            or repo.get("fork")

            or repo.get("archived")

            or repo.get("disabled")
        ):

            continue

        if (
            repo["owner"]["login"].casefold()
            == owner.casefold()
        ):

            continue

        if repo["id"] in seen_ids:

            continue

        seen_ids.add(repo["id"])

        repo["_contribution_count"] = len(
            commits.get(key, set())
        )

        selected.append(repo)

        print(
            f"Collaboration: {repo['full_name']} "
            f"| {repo['_contribution_count']} "
            "indexed commits"
        )

    # Stronger contributions appear first.

    selected.sort(
        key=lambda repo: (
            -repo["_contribution_count"],
            repo["full_name"].casefold(),
        )
    )

    print(
        f"Discovered {len(selected)} qualifying "
        "public collaborative repositories."
    )

    return selected
