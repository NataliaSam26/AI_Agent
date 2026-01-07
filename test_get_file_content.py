from functions.get_file_content import get_file_content

print('Result for current directory:')
print(f'{get_file_content("calculator", "main.py")}')
print("Result for 'pkg' directory:")
print(f'{get_file_content("calculator", "pkg/calculator.py")}')
print("Result for '/bin' directory:")
print(f'{get_file_content("calculator", "/bin/cat")}')
print("Result for '../' directory:")
print(f'{get_file_content("calculator", "pkg/does_not_exist.py")}')



