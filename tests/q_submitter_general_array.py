#!/groups/pupko/modules/python-anaconda3.6.5/bin/python

import argparse
import logging
import os
import subprocess
from subprocess import call
import tempfile
from pathlib import Path

#JOB_EXTENSION = '.pbs' if consts.PBS else '.slurm'

# ============================================================
# Configuration
# ============================================================


MAX_CONCURRENT_JOBS = 950
MAX_ARRAY_SIZE = 1000

# PBS consts
PBS_QUEUE = 'power-pupko'

# Slurm consts
SLURM_ACCOUNT = 'pupko-users_v2'
SLURM_PARTITION = 'power-general-shared-pool'



# ============================================================
# PBS header
# ============================================================

def add_qsub_header(
        qsub_file_content,
        queue_name,
        tmp_dir,
        prefix_name,
        CPUs,
        memory,
        MEMORY_SUFFIX):

    qsub_file_content += "#PBS -S /bin/bash\n"

    if int(CPUs) > 1:
        qsub_file_content += f"#PBS -l ncpus={CPUs}\n"

    if memory:
        qsub_file_content += (
            f"#PBS -l mem={memory}{MEMORY_SUFFIX}\n"
        )

    qsub_file_content += f"#PBS -q {queue_name}@power9\n"
    qsub_file_content += f"#PBS -N {prefix_name}\n"
    qsub_file_content += f"#PBS -e {tmp_dir}\n"
    qsub_file_content += f"#PBS -o {tmp_dir}\n"
    qsub_file_content += "#PBS -r y\n"
    qsub_file_content += "hostname\n"
    qsub_file_content += f"echo job_name: {prefix_name}\n"
    qsub_file_content += "echo $PBS_JOBID\n"

    return qsub_file_content


# ============================================================
# Slurm header
# ============================================================

def add_slurm_header(
        sbatch_file_content,
        queue_name,
        tmp_dir,
        prefix_name,
        CPUs,
        memory,
        JOB_ID_ENVIRONMENT_VARIABLE,
        MEMORY_SUFFIX):

    sbatch_file_content += (
        f"#SBATCH --job-name={prefix_name}\n"
    )

    sbatch_file_content += (
        f"#SBATCH -A {SLURM_ACCOUNT}\n"
    )

    sbatch_file_content += (
        f"#SBATCH -p {SLURM_PARTITION}\n"
    )

    sbatch_file_content += (
        "#SBATCH --qos=public\n"
    )

    sbatch_file_content += (
        "#SBATCH --ntasks=1\n"
    )

    sbatch_file_content += (
        f"#SBATCH --cpus-per-task={CPUs}\n"
    )

    sbatch_file_content += (
        "#SBATCH --mem-per-cpu=4G\n"
    )

    sbatch_file_content += (
        "#SBATCH --time=120:00:00\n"
    )

    if memory:
        sbatch_file_content += (
            f"#SBATCH --mem={memory}{MEMORY_SUFFIX}\n"
        )

    # %A = array/master job ID
    # %a = array task ID
    sbatch_file_content += (
        f"#SBATCH --output={tmp_dir}/{prefix_name}_%A_%a.out\n"
    )

    sbatch_file_content += (
        f"#SBATCH --error={tmp_dir}/{prefix_name}_%A_%a.err\n"
    )

    sbatch_file_content += (
        f"echo Job ID: ${JOB_ID_ENVIRONMENT_VARIABLE}\n"
    )

    sbatch_file_content += (
        "echo Array Job ID: $SLURM_ARRAY_JOB_ID\n"
    )

    sbatch_file_content += (
        "echo Array Task ID: $SLURM_ARRAY_TASK_ID\n"
    )

    sbatch_file_content += (
        "echo Running on nodes: $SLURM_JOB_NODELIST\n"
    )

    sbatch_file_content += (
        "echo Allocated CPUs: $SLURM_JOB_CPUS_PER_NODE\n"
    )

    sbatch_file_content += (
        "source ~/.bashrc\n"
    )

    # This is the environment from your original script.
    # Your actual command subsequently activates Sparta2_env.
    sbatch_file_content += (
        "conda activate Guidance_py_env\n"
    )

    sbatch_file_content += (
        "export PATH=$CONDA_PREFIX/bin:$PATH\n"
    )

    return sbatch_file_content


# ============================================================
# Generate one array-job script
# ============================================================

def generate_job_file(
        logger,
        queue_name,
        tmp_dir,
        chunk_file,
        prefix_name,
        job_path,
        CPUs,
        memory,
        JOB_EXTENSION):

    """
    Generate one Slurm array job script.

    chunk_file contains lines in the format:

        COMMAND<TAB>JOB_NAME

    Each array task reads one line from the chunk file.
    """

    JOB_NAME_ENVIRONMENT_VARIABLE = (
        'PBS_JOBNAME'
        if JOB_EXTENSION == 'pbs'
        else 'SLURM_JOB_NAME'
    )

    JOB_ID_ENVIRONMENT_VARIABLE = (
        'PBS_JOBID'
        if JOB_EXTENSION == 'pbs'
        else 'SLURM_JOB_ID'
    )

    CHECK_JOB_DETAILS_COMMAND = (
        'qstat -f'
        if JOB_EXTENSION == 'pbs'
        else 'scontrol show job'
    )

    JOB_CPU_TIME_KEY = (
        'resources_used.cput = '
        if JOB_EXTENSION == 'pbs'
        else ''
    )

    JOB_WALL_TIME_KEY = (
        'resources_used.walltime = '
        if JOB_EXTENSION == 'pbs'
        else 'RunTime='
    )

    MEMORY_SUFFIX = (
        'gb'
        if JOB_EXTENSION == 'pbs'
        else 'G'
    )

    JOB_FILES_DEBUG_MODE = False

    job_file_content = (
        f'#!/bin/bash {"-x" if JOB_FILES_DEBUG_MODE else ""}\n'
    )

    # --------------------------------------------------------
    # Header
    # --------------------------------------------------------

    if JOB_EXTENSION == 'pbs':

        raise RuntimeError(
            "PBS is not supported by this array submitter."
        )

    else:

        job_file_content = add_slurm_header(
            job_file_content,
            queue_name,
            tmp_dir,
            prefix_name,
            CPUs,
            memory,
            JOB_ID_ENVIRONMENT_VARIABLE,
            MEMORY_SUFFIX
        )

    # --------------------------------------------------------
    # Array task command
    # --------------------------------------------------------

    chunk_file_absolute = os.path.abspath(chunk_file)

    job_file_content += f'''
# ============================================================
# Select command for this array task
# ============================================================

CHUNK_FILE="{chunk_file_absolute}"

echo "Chunk file: $CHUNK_FILE"
echo "Array task ID: $SLURM_ARRAY_TASK_ID"

if [ ! -f "$CHUNK_FILE" ]; then
    echo "ERROR: Chunk file does not exist:"
    echo "$CHUNK_FILE"
    exit 1
fi

# The array task IDs start at 1.
# Therefore task 1 reads line 1, task 2 reads line 2, etc.

LINE=$(sed -n "${{SLURM_ARRAY_TASK_ID}}p" "$CHUNK_FILE")

if [ -z "$LINE" ]; then
    echo "ERROR: No command found for array task $SLURM_ARRAY_TASK_ID"
    exit 1
fi

# The input format is:
#
# COMMAND<TAB>JOB_NAME
#
# Extract everything before the first TAB.
#CMD="${{LINE%%$'\\t'*}}"
CMD=$(printf '%s\n' "$LINE" | cut -f1)

if [ -z "$CMD" ]; then
    echo "ERROR: Empty command for array task $SLURM_ARRAY_TASK_ID"
    exit 1
fi

echo "------------------------------------------------------------"
echo "Array task: $SLURM_ARRAY_TASK_ID"
echo "Running command:"
echo "$CMD"
echo "------------------------------------------------------------"

# Execute the command
#bash -c "$CMD"
bash -c "source ~/.bashrc; $CMD"

STATUS=$?

echo "------------------------------------------------------------"
echo "Command exit status: $STATUS"
echo "------------------------------------------------------------"

exit $STATUS
'''

    # --------------------------------------------------------
    # Runtime logging
    # --------------------------------------------------------

    job_log_file_path = (
        f'{tmp_dir}/'
        f'$(echo ${JOB_NAME_ENVIRONMENT_VARIABLE})_'
        f'$(echo ${JOB_ID_ENVIRONMENT_VARIABLE})_'
        f'log.txt'
    )

    if JOB_EXTENSION == 'pbs':

        job_file_content += (
            f'{CHECK_JOB_DETAILS_COMMAND} '
            f'${JOB_ID_ENVIRONMENT_VARIABLE} | '
            f'grep -m 1 "{JOB_CPU_TIME_KEY}" '
            f'>> {job_log_file_path}\n'
        )

    job_file_content += (
        f'{CHECK_JOB_DETAILS_COMMAND} '
        f'${JOB_ID_ENVIRONMENT_VARIABLE} | '
        f'grep -m 1 "{JOB_WALL_TIME_KEY}" '
        f'>> {job_log_file_path}\n'
    )

    # --------------------------------------------------------
    # Write job file
    # --------------------------------------------------------

    with open(job_path, 'w') as job_fp:
        job_fp.write(job_file_content)

    os.chmod(job_path, 0o755)

    # --------------------------------------------------------
    # Debug
    # --------------------------------------------------------

    logger.debug('Generated array job file:')
    logger.debug('#' * 80)

    logger.debug(
        'job_path:\n' + job_path
    )

    logger.debug(
        '\njob_file_content:\n' + job_file_content
    )

    logger.debug(
        '\noutput files:\n' +
        os.path.join(
            tmp_dir,
            prefix_name + '_%A_%a.out'
        )
    )

    logger.debug('#' * 80)


# ============================================================
# Create a chunk file
# ============================================================

def create_chunk_file(
        input_file,
        chunk_lines,
        chunk_number,
        chunks_dir):

    """
    Create a chunk containing at most MAX_ARRAY_SIZE lines.

    Returns:
        path to chunk file
    """

    chunk_path = os.path.join(
        chunks_dir,
        f'chunk_{chunk_number:05d}.txt'
    )

    with open(chunk_path, 'w') as f:

        for line in chunk_lines:
            f.write(line)

    return chunk_path


# ============================================================
# Submit commands as chunked Slurm arrays
# ============================================================

def submit_cmds_from_file_to_q(
        logger,
        cmds_file,
        tmp_dir,
        queue_name,
        CPUs,
        dummy_delimiter='!@#',
        memory=None,
        start=0,
        end=None,
        additional_params='',
        JOB_EXTENSION='slurm'):

    """
    Submit commands from cmds_file as chunked Slurm arrays.

    Input format:

        COMMAND<TAB>JOB_NAME

    Example:

        cd /groups/pupko/kseniap/; conda activate Sparta2_env; python ... 10227_4 10227_4_TRUE.fas<TAB>cr_trees_10227_4_10227_4_TRUE.fas

    With:

        MaxArraySize = 1001
        MAX_CONCURRENT_JOBS = 950

    the input is divided into arrays of at most 1001 tasks.

    --start is 0-based and inclusive.
    --end is 0-based and exclusive.

    """

    if JOB_EXTENSION != 'slurm':

        raise ValueError(
            "This script supports Slurm only."
        )

    cmds_file = os.path.abspath(cmds_file)
    tmp_dir = os.path.abspath(tmp_dir)

    logger.info(
        f'Commands file: {cmds_file}'
    )

    logger.info(
        f'Temporary directory: {tmp_dir}'
    )

    logger.info(
        f'CPUs per task: {CPUs}'
    )

    logger.info(
        f'Memory: {memory if memory else "default"}'
    )

    logger.info(
        f'Maximum array size: {MAX_ARRAY_SIZE}'
    )

    logger.info(
        f'Maximum concurrent tasks per array: '
        f'{MAX_CONCURRENT_JOBS}'
    )

    logger.info(
        f'Start: {start}'
    )

    logger.info(
        f'End: {end if end is not None else "EOF"}'
    )

    # --------------------------------------------------------
    # Validate input
    # --------------------------------------------------------

    if not os.path.isfile(cmds_file):

        raise FileNotFoundError(
            f'Commands file does not exist: {cmds_file}'
        )

    os.makedirs(
        tmp_dir,
        exist_ok=True
    )

    # --------------------------------------------------------
    # Create a directory for chunks
    # --------------------------------------------------------

    chunks_dir = os.path.join(
        tmp_dir,
        'array_chunks'
    )

    os.makedirs(
        chunks_dir,
        exist_ok=True
    )

    logger.info(
        f'Chunk files will be stored in: {chunks_dir}'
    )

    # --------------------------------------------------------
    # Prefix
    # --------------------------------------------------------

    prefix_name = Path(cmds_file).stem

    # Slurm job-name length is cluster dependent.
    # Keeping it reasonably short is safer.
    prefix_name = prefix_name[:100]

    # --------------------------------------------------------
    # Read the input file and create chunks
    # --------------------------------------------------------

    chunk_number = 0
    chunk_lines = []
    total_commands = 0

    first_selected_line = None
    last_selected_line = None

    chunk_paths = []

    with open(cmds_file, 'r') as f_cmds:

        for line_number, line in enumerate(f_cmds):

            # Skip empty lines
            if not line.strip():
                continue

            # start is inclusive
            if line_number < start:
                continue

            # end is exclusive
            if end is not None and line_number >= end:
                break

            # ------------------------------------------------
            # Preserve original line exactly.
            # We parse the command later in the Slurm script.
            # ------------------------------------------------

            chunk_lines.append(line)

            total_commands += 1

            if first_selected_line is None:
                first_selected_line = line_number

            last_selected_line = line_number

            # ------------------------------------------------
            # Chunk is full
            # ------------------------------------------------

            if len(chunk_lines) >= MAX_ARRAY_SIZE:

                chunk_number += 1

                chunk_path = create_chunk_file(
                    cmds_file,
                    chunk_lines,
                    chunk_number,
                    chunks_dir
                )

                chunk_paths.append(
                    chunk_path
                )

                logger.info(
                    f'Created chunk {chunk_number}: '
                    f'{len(chunk_lines)} commands'
                )

                chunk_lines = []

    # --------------------------------------------------------
    # Write final partial chunk
    # --------------------------------------------------------

    if chunk_lines:

        chunk_number += 1

        chunk_path = create_chunk_file(
            cmds_file,
            chunk_lines,
            chunk_number,
            chunks_dir
        )

        chunk_paths.append(
            chunk_path
        )

        logger.info(
            f'Created chunk {chunk_number}: '
            f'{len(chunk_lines)} commands'
        )

    # --------------------------------------------------------
    # Nothing to submit
    # --------------------------------------------------------

    if total_commands == 0:

        logger.warning(
            'No commands found in the requested range.'
        )

        return

    logger.info(
        '============================================================'
    )

    logger.info(
        f'Total commands to submit: {total_commands:,}'
    )

    logger.info(
        f'Total arrays: {len(chunk_paths):,}'
    )

    logger.info(
        f'Original selected lines: '
        f'{first_selected_line} - {last_selected_line}'
    )

    logger.info(
        '============================================================'
    )

    # --------------------------------------------------------
    # Submit each chunk as an array
    # --------------------------------------------------------

    submitted_arrays = []

    for array_number, chunk_path in enumerate(
            chunk_paths,
            start=1):

        # Count commands in this chunk.
        with open(chunk_path) as f:
            n_tasks = sum(
                1 for line in f if line.strip()
            )

        array_spec = (
            f'1-{n_tasks}'
            f'%{MAX_CONCURRENT_JOBS}'
        )

        array_prefix = (
            f'{prefix_name}_a{array_number:03d}'
        )

        job_path = os.path.join(
            tmp_dir,
            array_prefix + '.sh'
        )

        logger.info(
            f'Preparing array {array_number}/'
            f'{len(chunk_paths)}'
        )

        logger.info(
            f'  Chunk: {chunk_path}'
        )

        logger.info(
            f'  Tasks: {n_tasks}'
        )

        logger.info(
            f'  Array specification: {array_spec}'
        )

        # ----------------------------------------------------
        # Generate array script
        # ----------------------------------------------------

        generate_job_file(
            logger=logger,
            queue_name=queue_name,
            tmp_dir=tmp_dir,
            chunk_file=chunk_path,
            prefix_name=array_prefix,
            job_path=job_path,
            CPUs=CPUs,
            memory=memory,
            JOB_EXTENSION=JOB_EXTENSION
        )

        # ----------------------------------------------------
        # Submit array
        # ----------------------------------------------------

        terminal_cmd = (
            f'sbatch '
            f'--array={array_spec} '
            f'{additional_params} '
            f'"{job_path}"'
        )

        logger.info(
            f'Submitting: {terminal_cmd}'
        )

        result = subprocess.run(
            terminal_cmd,
            shell=True,
            capture_output=True,
            text=True
        )

        # ----------------------------------------------------
        # Report Slurm output
        # ----------------------------------------------------

        if result.stdout.strip():

            logger.info(
                f'sbatch stdout: '
                f'{result.stdout.strip()}'
            )

        if result.stderr.strip():

            logger.info(
                f'sbatch stderr: '
                f'{result.stderr.strip()}'
            )

        # ----------------------------------------------------
        # Check submission
        # ----------------------------------------------------

        if result.returncode != 0:

            logger.error(
                f'FAILED to submit array {array_number}.'
            )

            logger.error(
                f'Command: {terminal_cmd}'
            )

            logger.error(
                f'Return code: {result.returncode}'
            )

            # Do NOT silently continue.
            raise RuntimeError(
                'Slurm array submission failed:\n'
                + result.stderr
            )

        submitted_arrays.append(
            result.stdout.strip()
        )

        logger.info(
            f'Array {array_number} submitted successfully.'
        )

    # --------------------------------------------------------
    # Final summary
    # --------------------------------------------------------

    logger.info(
        '============================================================'
    )

    logger.info(
        'Slurm array submission complete.'
    )

    logger.info(
        f'Commands submitted: {total_commands:,}'
    )

    logger.info(
        f'Arrays submitted: {len(submitted_arrays):,}'
    )

    logger.info(
        f'Maximum concurrent tasks per array: '
        f'{MAX_CONCURRENT_JOBS}'
    )

    logger.info(
        '============================================================'
    )


# ============================================================
# Main
# ============================================================

if __name__ == '__main__':

    parser = argparse.ArgumentParser(
        description=(
            'Submit a command file as chunked Slurm arrays. '
            'Input lines must have the format '
            'COMMAND<TAB>JOB_NAME.'
        )
    )

    parser.add_argument(
        'cmds_file',
        help=(
            'Text file containing commands. '
            'Each line must contain COMMAND<TAB>JOB_NAME.'
        ),
        type=lambda file_path: (
            str(file_path)
            if os.path.exists(file_path)
            else parser.error(
                f'{file_path} does not exist!'
            )
        )
    )

    parser.add_argument(
        'tmp_dir',
        help=(
            'Directory where Slurm scripts, chunks, '
            'output and error files will be written.'
        )
    )

    parser.add_argument(
        '-q',
        '--queue_name',
        help='Queue name.',
        default='pupkolab'
    )

    parser.add_argument(
        '--cpu',
        help='Number of CPUs per array task.',
        choices=[
            str(i) for i in range(1, 29)
        ],
        default='8'
    )

    parser.add_argument(
        '--memory',
        help='Memory to allocate in GB.',
        default=''
    )

    parser.add_argument(
        '--dummy_delimiter',
        help=(
            'Dummy delimiter used in the original '
            'submitter. Kept for compatibility.'
        ),
        default='!@#'
    )

    parser.add_argument(
        '--start',
        help=(
            'First input-file line to include, '
            '0-based and inclusive.'
        ),
        type=int,
        default=0
    )

    parser.add_argument(
        '--end',
        help=(
            'Input-file line at which to stop, '
            '0-based and exclusive. '
            'Default: end of file.'
        ),
        type=int,
        default=None
    )

    parser.add_argument(
        '-v',
        '--verbose',
        help='Increase output verbosity.',
        action='store_true'
    )

    parser.add_argument(
        '--additional_params',
        help=(
            'Additional parameters passed directly to sbatch.'
        ),
        default=''
    )

    parser.add_argument(
        '--JOB_EXTENSION',
        help='Queue handler. Only slurm is supported.',
        default='slurm',
        choices=['slurm']
    )

    args = parser.parse_args()

    # --------------------------------------------------------
    # Logging
    # --------------------------------------------------------

    if args.verbose:

        logging.basicConfig(
            level=logging.DEBUG,
            format='%(asctime)s - %(levelname)s - %(message)s'
        )

    else:

        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s'
        )

    logger = logging.getLogger('main')

    logger.debug(
        f'args = {args}'
    )

    # --------------------------------------------------------
    # Validate start/end
    # --------------------------------------------------------

    if args.start < 0:

        parser.error(
            '--start must be >= 0'
        )

    if (
        args.end is not None
        and args.end <= args.start
    ):

        parser.error(
            '--end must be greater than --start'
        )

    # --------------------------------------------------------
    # Create tmp directory
    # --------------------------------------------------------

    if not os.path.exists(args.tmp_dir):

        logger.info(
            f'{args.tmp_dir} does not exist. '
            f'Creating directory...'
        )

        os.makedirs(
            args.tmp_dir,
            exist_ok=True
        )

    # --------------------------------------------------------
    # Submit
    # --------------------------------------------------------

    submit_cmds_from_file_to_q(
        logger=logger,
        cmds_file=args.cmds_file,
        tmp_dir=args.tmp_dir,
        queue_name=args.queue_name,
        CPUs=args.cpu,
        dummy_delimiter=args.dummy_delimiter,
        memory=args.memory,
        start=args.start,
        end=args.end,
        additional_params=args.additional_params,
        JOB_EXTENSION=args.JOB_EXTENSION
    )