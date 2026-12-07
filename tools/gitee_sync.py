# -*- coding: utf-8 -*-
"""把 GitHub 上的发布资产同步到 Gitee 公开发布仓（更新备用源）。

用法：python tools/gitee_sync.py [版本]   # 默认读 Cargo.toml
仓库：https://gitee.com/yangshengzhe/pipie-releases （公开，只放二进制，不放源码）
约定：
  version.txt              最新版本号（客户端备用源检查用）
  v<ver>/PiPie.exe         exe
  v<ver>/SHA256SUMS        校验文件
  v<ver>/pipie-v<ver>-win64.zip
"""
import hashlib, json, os, re, shutil, subprocess, sys, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
REPO_DIR = os.path.join(HERE, '_gitee_assets')
REMOTE = 'https://gitee.com/yangshengzhe/pipie-releases.git'


def version():
    if len(sys.argv) > 1:
        return sys.argv[1].lstrip('v')
    txt = open(os.path.join(ROOT, 'Cargo.toml'), encoding='utf-8').read()
    return re.search(r'^version\s*=\s*"([^"]+)"', txt, re.M).group(1)


def get(url, octet=False):
    h = {'User-Agent': 'PiPie-release-sync'}
    if octet:
        h['Accept'] = 'application/octet-stream'
    req = urllib.request.Request(url, headers=h)
    return urllib.request.urlopen(req, timeout=90).read()


def main():
    ver = version()
    tag = 'v' + ver
    api = f'https://api.github.com/repos/lifeFxxker/pipie/releases/tags/{tag}'
    rel = json.loads(get(api))
    assets = {a['name']: (a['url'], a['browser_download_url']) for a in rel.get('assets', [])}
    need = ['PiPie.exe', 'SHA256SUMS', f'pipie-{tag}-win64.zip']
    if not os.path.isdir(os.path.join(REPO_DIR, '.git')):
        subprocess.run(['git', 'clone', '-q', REMOTE, REPO_DIR], check=True)
    subprocess.run(['git', '-C', REPO_DIR, 'pull', '-q', '--ff-only'], check=False)
    dst = os.path.join(REPO_DIR, tag)
    os.makedirs(dst, exist_ok=True)
    for name in need:
        if name not in assets:
            raise SystemExit(f'GitHub release 缺资产：{name}')
        api_url, dl_url = assets[name]
        try:
            data = get(api_url, octet=True)   # API 下载走 objects.githubusercontent，直连更稳
        except Exception:
            data = get(dl_url)
        open(os.path.join(dst, name), 'wb').write(data)
        print('got', name, len(data))
    sums = open(os.path.join(dst, 'SHA256SUMS'), encoding='utf-8').read()
    exe = open(os.path.join(dst, 'PiPie.exe'), 'rb').read()
    got = hashlib.sha256(exe).hexdigest()
    if got not in sums:
        raise SystemExit(f'exe SHA256 与 SHA256SUMS 不符：{got}')
    open(os.path.join(REPO_DIR, 'version.txt'), 'w', encoding='utf-8', newline='').write(ver + '\r\n')
    # 更新说明（客户端从 Gitee 检查时读 v<ver>/NOTES.txt）
    body = (rel.get('body') or '').strip()
    with open(os.path.join(dst, 'NOTES.txt'), 'w', encoding='utf-8', newline='') as f:
        f.write(body + '\r\n' if body else '')
    print('notes', len(body))
    subprocess.run(['git', '-C', REPO_DIR, 'add', tag, 'version.txt'], check=True)
    subprocess.run(['git', '-C', REPO_DIR, '-c', 'user.name=PiPie', '-c', 'user.email=pipie@local',
                    'commit', '-qm', f'release: {ver} assets'], check=False)
    env = dict(os.environ, GIT_TERMINAL_PROMPT='0')
    subprocess.run(['git', '-C', REPO_DIR, 'push', '-q', REMOTE, 'master:master'], check=True, env=env)
    print(f'Gitee 同步完成：{tag}（{len(exe)} bytes，sha256={got[:12]}…）')


if __name__ == '__main__':
    main()
