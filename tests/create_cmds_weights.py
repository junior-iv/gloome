from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
MSA_DIR = SCRIPT_DIR / 'MAFFT_RESULTS'
LOGS_DIR = SCRIPT_DIR / 'LOGS'
WEIGHTS_DIR = SCRIPT_DIR / 'WEIGHTS'
WEIGHTS_DIR.mkdir(parents=True, exist_ok=True)
TREES_DIR = Path('/groups/pupko/kseniap/DataSets/OrthoMaM_v12a_new/SIM_DISTANT/TRUE_TREES')
INPUT_DIR = Path('/groups/pupko/kseniap/DataSets/OrthoMaM_v12a_new/SIM_DISTANT/TRUE_SEQ')
ENV_ACTIVATE = 'conda activate /groups/pupko/kseniap/miniconda3/envs/Sparta2_env'

script = SCRIPT_DIR / 'weights_calculator.py'
cmds_list = WEIGHTS_DIR / 'cmds_weights.txt'
exts = {'.fasta', '.afa', '.fas'}

with open(cmds_list, 'w') as f:
    for file in sorted(MSA_DIR.iterdir()):
        if file.is_file() and file.suffix.lower() in exts:
            stem = file.name[:-len(file.suffix)]
            if not stem.endswith('_mafft'):
                continue

            code = stem[:-len('_mafft')]
            tree_file = TREES_DIR / f'{code}_true.tree'
            if not tree_file.exists():
                print(f'Warning: missing tree for {code}')
                continue

            job_name = f'weights_{code}'
            output_file = WEIGHTS_DIR / f'{code}_weights.csv'
            cmd = f'cd {SCRIPT_DIR}; {ENV_ACTIVATE}; python {script} {file} {tree_file} {output_file}\t{job_name}\n'
            f.write(cmd)