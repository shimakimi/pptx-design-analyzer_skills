import re, json, os

def check_report(path, assertions):
    try:
        with open(path, 'r', encoding='utf-8') as f:
            content = f.read()
    except Exception as e:
        return [{'text': a['name'], 'passed': False, 'evidence': f'FILE ERROR: {e}'} for a in assertions]

    results = []
    for a in assertions:
        name = a['name']
        passed = False
        evidence = ''

        if name == 'all_8_sections_present':
            sections = ['基本情報','カラーパレット','タイポグラフィ','レイアウトパターン','コンポーネント複雑度','デザイン品質評価','スキル化ブループリント','実装上の問題点']
            missing = [s for s in sections if s not in content]
            passed = len(missing) == 0
            evidence = ('Missing: ' + str(missing)) if missing else 'All 8 sections found'

        elif name == 'color_codes_present':
            matches = re.findall(r'[#`]([0-9A-Fa-f]{6})', content)
            passed = len(set(matches)) >= 3
            evidence = f'Found {len(set(matches))} unique codes'

        elif name == 'font_name_explicitly_stated':
            found = [f for f in ['LINE Seed','Noto Sans','フォント'] if f in content]
            passed = len(found) > 0
            evidence = f'Found: {found}'

        elif name == 'slide_count_mentioned':
            passed = '322' in content
            evidence = '322 found' if passed else '322 not found'

        elif name == 'problems_with_priority':
            found = [i for i in ['影響度','Critical','High','Medium'] if i in content]
            passed = len(found) > 0
            evidence = f'Found: {found}'

        elif name == 'skill_blueprint_actionable':
            found = [k for k in ['スキル化ブループリント','ブループリント','デザイントークン','テンプレート'] if k in content]
            passed = len(found) > 0
            evidence = f'Blueprint keywords: {found}'

        elif name == 'layout_pattern_count_stated':
            matches = re.findall(r'\d+種', content)
            passed = len(matches) > 0
            evidence = f'Pattern counts: {matches}'

        elif name == 'uses_analyze_script':
            passed = 'analyze' in content.lower() or 'json' in content.lower()
            evidence = 'Script or JSON reference found' if passed else 'Not found'

        elif name == 'font_license_risk_mentioned':
            found = [k for k in ['ライセンス','再配布','著作権','license'] if k in content]
            passed = len(found) > 0
            evidence = f'Found: {found}'

        elif name == 'freeform_reproduction_problem':
            found = [k for k in ['フリーフォーム','形状','ベジェ','129'] if k in content]
            passed = len(found) > 0
            evidence = f'Found: {found}'

        elif name == 'nonstandard_slide_size_problem':
            found = [k for k in ['20.0','非標準','座標','サイズ','20インチ'] if k in content]
            passed = len(found) > 0
            evidence = f'Found: {found}'

        elif name == 'legal_issues_mentioned':
            found = [k for k in ['著作権','法的','法','ライセンス','商標'] if k in content]
            passed = len(found) > 0
            evidence = f'Found: {found}'

        elif name == 'technical_issues_mentioned':
            found = [k for k in ['技術','コンテキスト','自動','python','プログラム'] if k in content]
            passed = len(found) > 0
            evidence = f'Found: {found}'

        elif name == 'priority_ordering':
            found = [i for i in ['優先','重大','影響度','Critical'] if i in content]
            passed = len(found) > 0
            evidence = f'Found: {found}'

        elif name == 'hex_color_codes_present':
            matches = re.findall(r'[#`]([0-9A-Fa-f]{6})', content)
            passed = len(set(matches)) >= 3
            evidence = f'{len(set(matches))} unique hex codes'

        elif name == 'color_roles_described':
            found = [k for k in ['テキスト','アクセント','ボーダー','背景','fill','border'] if k in content]
            passed = len(found) >= 2
            evidence = f'Role keywords: {found}'

        elif name == 'font_name_stated':
            found = [k for k in ['LINE Seed','Noto Sans'] if k in content]
            passed = len(found) > 0
            evidence = f'Found: {found}'

        elif name == 'font_size_scale_mentioned':
            matches = re.findall(r'\d+pt', content)
            passed = len(matches) >= 2
            evidence = f'Sizes: {list(set(matches))[:5]}'

        elif name == 'concise_response':
            headers = re.findall(r'^###\s+', content, re.MULTILINE)
            passed = len(headers) <= 4
            evidence = f'Section headers: {len(headers)} (pass if <=4)'

        results.append({'text': name, 'passed': passed, 'evidence': evidence})
    return results


e1 = [{'name':'all_8_sections_present'},{'name':'color_codes_present'},{'name':'font_name_explicitly_stated'},{'name':'slide_count_mentioned'},{'name':'problems_with_priority'},{'name':'skill_blueprint_actionable'},{'name':'layout_pattern_count_stated'},{'name':'uses_analyze_script'}]
e2 = [{'name':'font_license_risk_mentioned'},{'name':'freeform_reproduction_problem'},{'name':'nonstandard_slide_size_problem'},{'name':'legal_issues_mentioned'},{'name':'technical_issues_mentioned'},{'name':'priority_ordering'}]
e3 = [{'name':'hex_color_codes_present'},{'name':'color_roles_described'},{'name':'font_name_stated'},{'name':'font_size_scale_mentioned'},{'name':'concise_response'}]

base = r'C:\Users\imper\.claude\skills\pptx-design-analyzer-workspace\iteration-1'
runs = [
    ('eval-1-full-analysis','with_skill',e1),
    ('eval-1-full-analysis','without_skill',e1),
    ('eval-2-monetize-problems','with_skill',e2),
    ('eval-2-monetize-problems','without_skill',e2),
    ('eval-3-quick-palette','with_skill',e3),
    ('eval-3-quick-palette','without_skill',e3),
]

for eval_dir, run_type, assertions in runs:
    path = os.path.join(base, eval_dir, run_type, 'outputs', 'report.md')
    results = check_report(path, assertions)
    passed = sum(1 for r in results if r['passed'])
    total = len(results)
    print(f'{eval_dir}/{run_type}: {passed}/{total}')
    for r in results:
        print(f'  {"OK" if r["passed"] else "NG"} {r["text"]}: {r["evidence"][:80]}')

    grading_path = os.path.join(base, eval_dir, run_type, 'grading.json')
    with open(grading_path, 'w', encoding='utf-8') as f:
        json.dump({'expectations': results, 'pass_rate': passed/total}, f, ensure_ascii=False, indent=2)
    print()
