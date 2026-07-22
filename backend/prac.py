# zipped = list(zip(list_one, list_two))

# flatted_list = [item for tuples_pair in zipped for item in tuples_pair]

#  print(flatted_list)

merged_list = []

list_one = [1, 4, 9]
list_two = [3, 7, 8]
i = 0
j = 0

while i < len(list_one) and j < len(list_two):
    if list_one[i] < list_two[j]:
        merged_list.append(list_one[i])
        i += 1
    elif list_one[i] > list_two[j]:
        merged_list.append(list_two[j])
        j += 1
    else:
        merged_list.append(list_one[i])
        i += 1
        j += 1

if i < len(list_one):
    merged_list.extend(list_one[i:])


if j < len(list_one):
    merged_list.extend(list_two[j:])


print(merged_list)
