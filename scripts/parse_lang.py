import openpyxl,xlrd,csv,sys
U='/mnt/user-data/uploads/'
def rows_xlsx(f):
    ws=openpyxl.load_workbook(U+f,read_only=True)['Sheet1']
    for r in ws.iter_rows(min_row=7,values_only=True): yield r
def rows_xls(f):
    s=xlrd.open_workbook(U+f).sheet_by_index(0)
    for i in range(6,s.nrows): yield s.row_values(i)
def num(x):
    try: return int(float(x))
    except: return 0
out=[]
for year,kind,gen in [(2001,'block',rows_xls('1e48dc2e-PC01_C16_18.xls')),(2001,'town',rows_xls('dab38d9f-PC01_C16_CITY_18.xls')),(2011,'block',rows_xlsx('a0c6881d-DDW-C16-STMT-MDDS-1800.XLSX')),(2011,'town',rows_xlsx('918725c8-DDW-C16-TOWN-STMT-MDDS-1800.XLSX'))]:
    for r in gen:
        if not r or r[0] in (None,''): continue
        d,t=str(r[2]).strip(),str(r[3]).strip()
        code=str(r[5]).strip(); name=str(r[6]).strip()
        if kind=='block': level='state' if set(t)<={'0'} and set(d)<={'0'} else ('district' if set(t)<={'0'} else 'tehsil')
        else: level=('state' if set(d)<={'0'} else 'district') if set(t)<={'0'} else 'town'
        out.append([year,level,d,t,str(r[4]).strip(),code,name,num(r[7]),num(r[8]),num(r[9]),num(r[10]),num(r[13]),kind,'group' if code.endswith('000') else ('others' if code.endswith('999') else 'tongue')])
w=csv.writer(open('language_all.csv','w',newline=''))
w.writerow(['year','level','dist','sub','area','code','name','total_p','total_m','total_f','rural_p','urban_p','kind','rowtype']); w.writerows(out)
print(len(out))
