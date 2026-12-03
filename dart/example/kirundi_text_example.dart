import 'package:kirundi_text/kirundi_text.dart';

void main() {
  print(toWords(1500)); // igihumbi n'amajana atanu
  print(toWords(3, cls: 2)); // batatu  (abantu batatu)
  print(fromWords("mirongo ibiri n'icenda")); // 29
  print(moneyWords(15000)); // amafaranga ibihumbi cumi na bitanu
  print(formatDate(2026, 12, 3)); // Kuwa kane, 3 Kigarama 2026
  print(parseMonth('kigarama')); // 12
  print(tokens("n'amajana abiri")); // [n', amajana, abiri]
  print(expandNumbers('Nafashe 3 abantu')); // Nafashe gatatu abantu
}
