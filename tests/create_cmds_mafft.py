from pathlib import Path

BIN_DIR = Path('/gloome/tests')
INPUT_DIR = Path('/groups/pupko/kseniap/DataSets/OrthoMaM_v12a_new/SIM_DISTANT/TRUE_SEQ')
OUTPUT_DIR = BIN_DIR / 'out'
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
LOG_DIR = BIN_DIR / 'log'
LOG_DIR.mkdir(parents=True, exist_ok=True)

cmds_list = OUTPUT_DIR / 'cmds_mafft.txt'
exts = {'.fasta', '.afa', '.fas'}
options = ['--retree', '2', '--maxiterate', '0']
with open(cmds_list, 'w') as f:
    for file in INPUT_DIR.iterdir():
        if file.is_file() and file.suffix.lower() in exts:
            code = file.name[:-len(file.suffix)]

            job_name = f'mafft_{code}'
            env_activate = 'conda activate /groups/pupko/kseniap/miniconda3/envs/Sparta2_env'
            script = 'mafft '
            script = script + ' '.join(options)
            output_file = OUTPUT_DIR / f'{code}_mafft{file.suffix}'
            cmd = f'cd /gloome/tests/; {env_activate}; {script} {file} > {output_file}\t{job_name}\n'
            f.write(cmd)