from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = SCRIPT_DIR / 'MAFFT_RESULTS'
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
LOGS_DIR = SCRIPT_DIR / 'LOGS'
LOGS_DIR.mkdir(parents=True, exist_ok=True)
WEIGHTS_DIR = SCRIPT_DIR / 'WEIGHTS'
WEIGHTS_DIR.mkdir(parents=True, exist_ok=True)
INPUT_DIR = Path('/groups/pupko/kseniap/DataSets/OrthoMaM_v12a_new/SIM_DISTANT/TRUE_SEQ')
ENV_ACTIVATE = 'conda activate /groups/pupko/kseniap/miniconda3/envs/Sparta2_env'

cmds_list = OUTPUT_DIR / 'cmds_mafft.txt'
exts = {'.fasta', '.afa', '.fas'}
options = ['--retree', '2', '--maxiterate', '0']
script = 'mafft '
script = script + ' '.join(options)

with open(cmds_list, 'w') as f:
    for file in INPUT_DIR.iterdir():
        if file.is_file() and file.suffix.lower() in exts:
            code = file.name[:-len(file.suffix)]

            job_name = f'mafft_{code}'
            output_file = OUTPUT_DIR / f'{code}_mafft{file.suffix}'
            cmd = f'cd {SCRIPT_DIR}; {ENV_ACTIVATE}; {script} {file} > {output_file}\t{job_name}\n'
            f.write(cmd)