"""Consume a relocated installation without source-tree headers or build targets."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import tempfile


def run(*args, env=None):
    subprocess.run([str(arg) for arg in args], check=True, timeout=150, env=env)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--build', type=Path, required=True)
    parser.add_argument('--config', default='Release')
    parser.add_argument('--cmake', default='cmake')
    parser.add_argument('--ctest', default='ctest')
    parser.add_argument('--library-only', action='store_true')
    args = parser.parse_args()
    cache = {}
    for line in (args.build / 'CMakeCache.txt').read_text(encoding='utf-8').splitlines():
        if line and not line.startswith(('#', '//')) and '=' in line and ':' in line:
            name, value = line.split('=', 1)
            cache[name.split(':', 1)[0]] = value
    config = args.config or cache.get('CMAKE_BUILD_TYPE') or 'Release'
    platform_args = ['-G', cache['CMAKE_GENERATOR']]
    for flag, name in (('-A', 'CMAKE_GENERATOR_PLATFORM'), ('-T', 'CMAKE_GENERATOR_TOOLSET')):
        if cache.get(name): platform_args.extend([flag, cache[name]])
    for name in ('CMAKE_C_COMPILER', 'CMAKE_TOOLCHAIN_FILE', 'VCPKG_TARGET_TRIPLET', 'OPENSSL_ROOT_DIR'):
        if cache.get(name): platform_args.append('-D' + name + '=' + cache[name])
    with tempfile.TemporaryDirectory(prefix='install-check-', dir=args.build) as temp:
        work = Path(temp).resolve()
        optional_env = None
        if args.library_only:
            deny = work / 'deny-optional-tools'
            deny.mkdir()
            for tool in ('python', 'python3', 'cargo', 'rustc', 'lean', 'lake'):
                script = deny / (tool + ('.cmd' if os.name == 'nt' else ''))
                script.write_text('@exit /b 99\n' if os.name == 'nt' else '#!/bin/sh\nexit 99\n')
                script.chmod(0o755)
            optional_env = dict(os.environ)
            optional_env['PATH'] = str(deny) + os.pathsep + optional_env.get('PATH', '')
            args.build = work / 'library'
            run(args.cmake, '-S', Path(__file__).resolve().parents[1], '-B', args.build,
                '-DCMAKE_BUILD_TYPE=' + config, '-DBUILD_TESTING=OFF',
                '-DCRYPTO_BUILD_RESEARCH=OFF', '-DCRYPTO_BUILD_EXACT_RESEARCH=OFF',
                '-DCRYPTO_BUILD_STRUCTURAL_RESEARCH=OFF',
                '-DCRYPTO_BUILD_BENCHMARKS=OFF', '-DCMAKE_DISABLE_FIND_PACKAGE_Python3=TRUE',
                '-DCMAKE_INSTALL_INCLUDEDIR=include/crossweave', *platform_args, env=optional_env)
            run(args.cmake, '--build', args.build, '--config', config, env=optional_env)
            product_cache = (args.build / 'CMakeCache.txt').read_text(encoding='utf-8')
            assert 'Python3_EXECUTABLE:' not in product_cache and '_Python3_EXECUTABLE:' not in product_cache
            cache['CMAKE_INSTALL_INCLUDEDIR'] = 'include/crossweave'
        stage, prefix = work / 'stage', work / 'relocated'
        run(args.cmake, '--install', args.build, '--prefix', stage, '--config', config)
        stage.rename(prefix)
        headers = sorted(p.relative_to(prefix).as_posix() for p in prefix.rglob('*.h'))
        assert headers == [cache['CMAKE_INSTALL_INCLUDEDIR'] + '/crossweave.h'], headers
        archives = [p for p in prefix.rglob('*') if p.suffix in ('.a', '.lib')]
        assert len(archives) == 1 and archives[0].name in ('libcrossweave.a', 'crossweave.lib')
        assert not any('phase2' in p.name or 'scalar' in p.name or 'cw_options' in p.name
                       for p in prefix.rglob('*'))
        for file in prefix.rglob('*'):
            if file.is_file():
                assert file.suffix in ('.h', '.a', '.lib', '.cmake'), file
                assert not any(word in file.relative_to(prefix).as_posix().lower()
                               for word in ('research', 'reference', 'rust', 'proofs', 'fault', 'lifecycle')), file
        source, build = work / 'source', work / 'consumer'
        shutil.copytree(Path(__file__).resolve().parents[1] / 'examples' / 'consumer', source)
        command = [args.cmake, '-S', source, '-B', build, '-DCMAKE_PREFIX_PATH=' + str(prefix),
                   '-DCMAKE_BUILD_TYPE=' + config, *platform_args]
        run(*command, env=optional_env)
        run(args.cmake, '--build', build, '--config', config, env=optional_env)
        run(args.ctest, '--test-dir', build, '-C', config, '--output-on-failure', env=optional_env)
    print('Relocated public CMake package: permutation/AEAD KATs and authentication failure passed')


if __name__ == '__main__':
    main()
