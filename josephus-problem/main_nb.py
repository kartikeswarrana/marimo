import marimo

__generated_with = "0.23.4"
app = marimo.App(width="medium", layout_file="layouts/main_nb.slides.json")


@app.cell
def _():
    import marimo as mo
    import networkx as nx
    import matplotlib.pyplot as plt
    from tqdm import tqdm
    import numpy as np
    from matplotlib.colors import BoundaryNorm
    import matplotlib.patches as patches

    return BoundaryNorm, mo, np, nx, patches, plt, tqdm


@app.cell
def _(mo):
    n_s = mo.ui.number(value=6, label="n")
    k_s = mo.ui.number(2,10,value=2,label="k")
    return k_s, n_s


@app.cell
def _(mo, n_s):
    steps_s = mo.ui.number(0,n_s.value-1,label="steps")
    return (steps_s,)


@app.cell
def _(mo):
    a=mo.md("## Josephus Problem")
    b = mo.md("""
    ### Algorithm: $J(n, k) = ((J(n - 1, k) + k - 1) \\mod n) + 1$""")
    c=mo.md("### with base case $J(1, k) = 1$")
    d=mo.md("#### * This is in one-based indexing")
    text=mo.vstack([a,b,c,d])
    return (text,)


@app.cell
def _(k_s, n_s, steps_s):
    n = n_s.value
    k = k_s.value
    steps = steps_s.value
    people_s = list(range(1, n + 1))
    people_l = list(range(1, n + 1))
    return k, n, people_l, people_s, steps


@app.cell
def _(BoundaryNorm, k, n, np, patches, plt, tqdm):
    def josephus_fast(total_people, step):
        survivor = 0
        for size in range(2, total_people + 1):
            survivor = (survivor + step) % size
        return survivor + 1


    def generate_data(max_people):
        records = []

        for total_people in tqdm(range(1, max_people + 1), desc="n loop"):
            for step in range(1, total_people + 1):
                survivor = josephus_fast(total_people, step)
                records.append([total_people, step, survivor])

        return np.array(records, dtype=int)


    def build_grid(dataset):
        people_vals = dataset[:, 0]
        step_vals = dataset[:, 1]
        survivor_vals = dataset[:, 2]

        max_people_val = people_vals.max()
        max_step_val = step_vals.max()

        grid = np.full((max_step_val, max_people_val), np.nan)

        grid[step_vals - 1, people_vals - 1] = survivor_vals

        grid_masked = np.ma.masked_invalid(grid)

        return grid_masked, max_people_val, max_step_val

    """
    def make_plot(grid_masked, max_people_val, max_step_val):
        fig1, ax = plt.subplots(figsize=(6, 6))

        # ---- DISCRETE LEVELS ----
        levels = np.arange(1, max_people_val + 2)   # 1,2,...,n
        norm = BoundaryNorm(levels, ncolors=plt.cm.rainbow.N, clip=True)

        im = ax.imshow(
            grid_masked,
            origin="lower",
            aspect="auto",
            cmap="rainbow",   # change from grey
            norm=norm         # <-- IMPORTANT
        )

        # ---- DISCRETE COLORBAR ----
        cbar = fig1.colorbar(im, ax=ax, ticks=np.arange(1, max_people_val + 1))
        cbar.set_label("survivor (p)")

        ax.set_xticks(np.arange(max_people_val))
        ax.set_xticklabels(np.arange(1, max_people_val + 1))

        ax.set_yticks(np.arange(max_step_val))
        ax.set_yticklabels(np.arange(1, max_step_val + 1))

        ax.set_xlabel("n (people)")
        ax.set_ylabel("k (step)")
        ax.set_title("Josephus heatmap (discrete)")

        fig1.tight_layout()

        return fig1
    """

    def make_plot(grid_masked, max_people_val, max_step_val, highlight=None):
        fig1, ax = plt.subplots(figsize=(6, 6))

        levels = np.arange(1, max_people_val + 2)
        norm = BoundaryNorm(levels, ncolors=plt.cm.viridis.N, clip=True)

        im = ax.imshow(
            grid_masked,
            origin="lower",
            aspect="auto",
            cmap="viridis",
            norm=norm
        )

        cbar = fig1.colorbar(im, ax=ax, ticks=np.arange(1, max_people_val + 1))
        cbar.set_label("survivor (p)")

        ax.set_xticks(np.arange(max_people_val))
        ax.set_xticklabels(np.arange(1, max_people_val + 1))

        ax.set_yticks(np.arange(max_step_val))
        ax.set_yticklabels(np.arange(1, max_step_val + 1))

        ax.set_xlabel("n (people)")
        ax.set_ylabel("k (step)")
        ax.set_title("Josephus heatmap")

        # ---- highlight box ----
        if highlight is not None:
            target_n, target_k = highlight

            rect = patches.Rectangle(
                (target_n - 1 - 0.5, target_k - 1 - 0.5),
                1, 1,
                linewidth=2,
                edgecolor='red',
                facecolor='none'
            )
            ax.add_patch(rect)

        fig1.tight_layout()
        return fig1

    # ===== run =====

    max_people = n

    dataset = generate_data(max_people)

    grid_masked, max_people_val, max_step_val = build_grid(dataset)

    fig1 = make_plot(grid_masked, max_people_val, max_step_val, highlight=(n, k))
    return (fig1,)


@app.cell
def _(
    fig1,
    k,
    k_s,
    mo,
    n_s,
    nx,
    people_l,
    people_s,
    plt,
    steps,
    steps_s,
    text,
):
    #-----for final index calculation
    index_l=0
    while len(people_l) > 1:
            index_l = (index_l + k - 1) % len(people_l)
            people_l.pop(index_l)
    #--------------------------------

    #---------for each step index calculation-------------
    index = 0
    for _ in range(steps):
        if len(people_s) == 0:
            break
        index = (index + k - 1) % len(people_s)
        people_s.pop(index)
    #---------------------------


    G = nx.Graph()
    G.add_nodes_from(people_s)
    G = nx.cycle_graph(people_s)

    pos = nx.circular_layout(G)

    fig, ax = plt.subplots()
    nx.draw(G, pos, with_labels=True, node_color="orange",ax=ax)


    e=mo.md(f"### The last person surviving is {people_l[0]}")
    mo.hstack([mo.vstack([text,e,n_s, k_s, steps_s]),mo.hstack([fig,fig1])])
    return


@app.cell
def _():
    return


if __name__ == "__main__":
    app.run()
