// Narrow test fixture for the January SelectCoins function. See license.txt.
// Input: height, displayed transaction ID, spend height (0 if unspent at 524).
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
    int height;
    bool fSpent;
    bool IsFinal() const { return true; }
    int64 GetCredit() const { return 50 * coin; }
};
map<uint256, CWalletTx> mapWallet;
#define CRITICAL_BLOCK(lock) if (true)
string FormatMoney(int64 amount) { return to_string(amount); }
#include "select.inc"

struct Reward { string id; int spend; };
map<int, Reward> rewards;
void add(int height, int tip) {
    const Reward& r = rewards.at(height);
    if (height + 119 <= tip && (r.spend == 0 || r.spend > tip))
        mapWallet[r.id] = {height, false};
}
int choose(int amount) {
    set<CWalletTx*> result;
    if (!SelectCoins(amount * coin, result) || result.size() != 1) exit(2);
    return (*result.begin())->height;
}
int main() {
    int h, spent;
    string id;
    while (cin >> h >> id >> spent) {
        if (id.size() != 64 || !rewards.emplace(h, Reward{id, spent}).second) return 3;
    }
    if (rewards.size() != 404 || !cin.eof()) return 4;
    for (const int tip : {169, 523}) {
        int anchor = tip == 169 ? 9 : 286;
        int amount = tip == 169 ? 10 : 25;
        int tested = 0;
        vector<int> replacements;
        for (auto const& entry : rewards) {
            mapWallet.clear();
            add(anchor, tip);
            add(entry.first, tip);
            if (mapWallet.size() < 2) continue;
            tested++;
            if (choose(amount) != anchor) replacements.push_back(entry.first);
        }
        if (tip == 169 && (tested != 49 || !replacements.empty())) return 5;
        if (tip == 523 && (tested != 401 || replacements != vector<int>{278})) return 6;
        cout << "Tip " << tip << ", competitors " << tested << ", replacements "
             << replacements.size() << '\n';
        for (int mask = 0; mask < 16; ++mask) {
            mapWallet.clear();
            add(anchor, tip);
            array<int, 4> targets{12, 64, 127, 131};
            for (int j = 0; j < 4; ++j)
                if (mask & (1 << j)) add(targets[j], tip);
            if (choose(amount) != anchor) return 7;
            if (tip == 523) {
                add(278, tip);
                if (choose(amount) != 278) return 8;
            }
        }
    }
}
