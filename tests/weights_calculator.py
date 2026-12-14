import sys
from pathlib import Path
import numpy as np
import pandas as pd
from Bio import AlignIO, Phylo


def compute_family_weights(msa_path: Path, tree_path: Path) -> pd.DataFrame:
    alignment = AlignIO.read(msa_path, "fasta")
    tree = Phylo.read(tree_path, "newick")

    taxon_names = [rec.id for rec in alignment]
    n_taxa = len(taxon_names)
    name_to_idx = {name: i for i, name in enumerate(taxon_names)}

    aln_matrix = np.array([list(str(rec.seq)) for rec in alignment])
    L = aln_matrix.shape[1]

    def normalize(w: np.ndarray) -> np.ndarray:
        s = np.sum(w)
        return w / s if s > 0 else np.ones(n_taxa) / n_taxa

    # 1. Equal weights
    w_equal = np.ones(n_taxa, dtype=float) / n_taxa

    # 2. ClustalW / Thompson-Higgins-Gibson (THG) tree weights
    w_clustal = np.zeros(n_taxa, dtype=float)
    for clade in tree.find_clades(order="preorder"):
        if clade == tree.root:
            continue
        branch_len = clade.branch_length if clade.branch_length is not None else 0.0
        terminals = clade.get_terminals()
        if terminals:
            share = branch_len / len(terminals)
            for leaf in terminals:
                if leaf.name in name_to_idx:
                    w_clustal[name_to_idx[leaf.name]] += share
    w_clustal = normalize(w_clustal)

    # 3. Gerstein-Sonnhammer-Chothia (GSC) tree weights
    def gsc_recursive(clade):
        if clade.is_terminal():
            branch_len = clade.branch_length if clade.branch_length is not None else 0.0
            return {clade.name: branch_len}

        child_dicts, child_sums = [], []
        for child in clade.clades:
            d = gsc_recursive(child)
            child_dicts.append(d)
            child_sums.append(sum(d.values()))

        branch_len = clade.branch_length if clade.branch_length is not None else 0.0
        total_child_weight = sum(child_sums)

        merged = {}
        for d, c_sum in zip(child_dicts, child_sums):
            if total_child_weight > 0:
                scale = (c_sum + branch_len * (c_sum / total_child_weight)) / c_sum
                for k, v in d.items():
                    merged[k] = v * scale
            else:
                share = branch_len / sum(len(x) for x in child_dicts)
                for k in d:
                    merged[k] = share
        return merged

    gsc_map = gsc_recursive(tree.root)
    w_gsc = np.zeros(n_taxa, dtype=float)
    for name, val in gsc_map.items():
        if name in name_to_idx:
            w_gsc[name_to_idx[name]] = val
    w_gsc = normalize(w_gsc)

    # 4. Vingron-Argos (Pairwise alignment distance weights)
    dist_mat = np.zeros((n_taxa, n_taxa), dtype=float)
    for i in range(n_taxa):
        for j in range(i + 1, n_taxa):
            valid = ~((aln_matrix[i] == "-") & (aln_matrix[j] == "-"))
            d = np.mean(aln_matrix[i, valid] != aln_matrix[j, valid]) if np.any(valid) else 0.0
            dist_mat[i, j] = dist_mat[j, i] = d
    w_vingron = normalize(np.sum(dist_mat, axis=1))

    # 5. Henikoff position-based weights
    w_henikoff = np.zeros(n_taxa, dtype=float)
    for col_idx in range(L):
        col = aln_matrix[:, col_idx]
        unique_chars, counts = np.unique(col, return_counts=True)
        r = len(unique_chars)
        char_to_count = dict(zip(unique_chars, counts))
        for seq_idx in range(n_taxa):
            w_henikoff[seq_idx] += 1.0 / (r * char_to_count[col[seq_idx]])
    w_henikoff = normalize(w_henikoff)

    return pd.DataFrame({
        "taxon": taxon_names,
        "equal": w_equal,
        "clustal_thg": w_clustal,
        "gsc": w_gsc,
        "vingron_argos": w_vingron,
        "henikoff": w_henikoff
    })


if __name__ == "__main__":
    msa_file = Path(sys.argv[1])
    tree_file = Path(sys.argv[2])
    out_csv = Path(sys.argv[3])

    df = compute_family_weights(msa_file, tree_file)
    df.to_csv(out_csv, index=False)