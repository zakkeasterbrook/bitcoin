// Narrow test fixture for the January SelectCoins function. See license.txt.
// Input per line: target cents, then triples of label, txid and credit cents.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <iostream>
#include <limits>
#include <map>
#include <set>
#include <string>
#include <vector>
using namespace std;
using int64 = int64_t;
// Fixed-length lowercase display hex has the same order as uint256::operator<.
using uint256 = string;
constexpr int64 coin = 100000000;
constexpr int64 _I64_MAX = numeric_limits<int64>::max();
struct CWalletTx {
    int height; int64 credit;
    bool fSpent;
    bool IsFinal() const { return true; }
    int64 GetCredit() const { return credit; }
};
map<uint256, CWalletTx> mapWallet;
#define CRITICAL_BLOCK(lock) if (true)
string FormatMoney(int64 amount) { return to_string(amount); }
#include "../four-rewards/select.inc"

#include <sstream>
int main() {
    string line;
    while (getline(cin, line)) {
        mapWallet.clear();
        istringstream in(line);
        int target, label, cents;
        string id;
        if (!(in >> target)) return 2;
        while (in >> label >> id >> cents) {
            if (id.size() != 64 || mapWallet.count(id)) return 3;
            mapWallet[id] = {label, cents * (coin / 100), false};
        }
        set<CWalletTx*> chosen;
        if (!SelectCoins(target * (coin / 100), chosen)) return 4;
        cout << "result";
        for (auto p : chosen) cout << " " << p->height;
        cout << endl;
    }
}
