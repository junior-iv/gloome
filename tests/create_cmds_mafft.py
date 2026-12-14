from pathlib import Path

BIN_DIR = Path(__file__).parent
INPUT_DIR = Path('/groups/pupko/kseniap/DataSets/OrthoMaM_v12a_new/SIM_DISTANT/TRUE_SEQ')
OUTPUT_DIR = BIN_DIR / 'out'
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
LOG_DIR = BIN_DIR / 'log'
LOG_DIR.mkdir(parents=True, exist_ok=True)
ENV_ACTIVATE = 'conda activate /groups/pupko/kseniap/miniconda3/envs/Sparta2_env'

cmds_list = OUTPUT_DIR / 'cmds_mafft.txt'
exts = {'.fasta', '.afa', '.fas'}
options = ['--retree', '2', '--maxiterate', '0']
with open(cmds_list, 'w') as f:
    for file in INPUT_DIR.iterdir():
        if file.is_file() and file.suffix.lower() in exts:
            code = file.name[:-len(file.suffix)]

            job_name = f'mafft_{code}'
            script = 'mafft '
            script = script + ' '.join(options)
            output_file = OUTPUT_DIR / f'{code}_mafft{file.suffix}'
            cmd = f'cd /gloome/tests/; {ENV_ACTIVATE}; {script} {file} > {output_file}\t{job_name}\n'
            f.write(cmd)